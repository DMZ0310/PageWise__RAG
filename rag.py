import gc
from datetime import datetime, timedelta, timezone
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import shutil
import time
from types import SimpleNamespace
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import urlopen

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import Ollama
from langchain_community.vectorstores import Chroma

VECTOR_STORE_ROOT = Path(__file__).resolve().parent / ".chroma"
HF_CACHE_ROOT = Path.home() / ".cache" / "huggingface" / "hub"
RETRIEVAL_CANDIDATE_COUNT = 8
FINAL_SOURCE_COUNT = 4
CACHE_METADATA_FILE = "metadata.json"
STALE_CACHE_DAYS = 14
DEFAULT_CONFIG = {
    "llm_model": "mistral",
    "embedding_model": "thenlper/gte-small",
    "chunk_size": 900,
    "chunk_overlap": 180,
    "retrieval_candidates": RETRIEVAL_CANDIDATE_COUNT,
    "final_sources": FINAL_SOURCE_COUNT,
    "guardrail_min_score": 0.32,
    "guardrail_strong_score": 0.58,
}
LLM_MODEL_OPTIONS = ["mistral", "llama3.2", "phi3"]
EMBEDDING_MODEL_OPTIONS = ["thenlper/gte-small", "sentence-transformers/all-MiniLM-L6-v2"]


class EmbeddingSetupError(RuntimeError):
    pass


class OllamaSetupError(RuntimeError):
    pass


def build_conversation_chain(document_set_id, documents=None, config=None):
    config = normalize_config(config)
    if not has_persisted_store(document_set_id) and not documents:
        raise ValueError("No PDF content was loaded.")
    ensure_ollama_model_available(config["llm_model"])

    embeddings = get_embeddings(config["embedding_model"])

    persist_directory = get_vector_store_path(document_set_id)
    collection_name = get_collection_name(document_set_id)

    if has_persisted_store(document_set_id):
        pdfsearch = Chroma(
            collection_name=collection_name,
            persist_directory=str(persist_directory),
            embedding_function=embeddings,
        )
        touch_cache_metadata(document_set_id)
        return build_retrieval_chain(pdfsearch, config), True

    chunks = split_documents(documents, config)

    persist_directory.mkdir(parents=True, exist_ok=True)
    pdfsearch = Chroma.from_documents(
        chunks,
        embeddings,
        collection_name=collection_name,
        persist_directory=str(persist_directory),
    )
    pdfsearch.persist()
    write_cache_metadata(document_set_id, chunks, config)

    return build_retrieval_chain(pdfsearch, config), False


def build_retrieval_chain(vector_store, config=None):
    config = normalize_config(config)
    llm = get_llm(config["llm_model"])

    def run(payload):
        query = payload["question"]
        chat_history = payload.get("chat_history", [])
        ranked_docs = retrieve_ranked_documents(vector_store, query, config)
        evidence_summary = assess_evidence(ranked_docs, config)
        prompt = build_prompt(query, chat_history, ranked_docs, evidence_summary)
        answer = llm.invoke(prompt)
        return {
            "answer": answer,
            "source_documents": ranked_docs,
            "evidence_summary": evidence_summary,
        }

    return run


def split_documents(documents, config=None):
    config = normalize_config(config)
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config["chunk_size"],
        chunk_overlap=config["chunk_overlap"],
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    split_chunks = []
    for doc in documents:
        section_documents = split_document_by_sections(doc)
        split_chunks.extend(text_splitter.split_documents(section_documents))

    for index, chunk in enumerate(split_chunks):
        chunk.metadata["chunk_index"] = index

    return split_chunks


@lru_cache(maxsize=4)
def get_embeddings(model_name):
    try:
        resolved_model = resolve_local_embedding_model(model_name)
        return HuggingFaceEmbeddings(
            model_name=resolved_model,
            model_kwargs={"device": "cpu", "local_files_only": True},
            encode_kwargs={"normalize_embeddings": False},
        )
    except Exception as exc:
        raise EmbeddingSetupError(
            "The embedding model could not be loaded from local files. Make sure the "
            "selected embedding model is already cached on this machine, or switch to a "
            "local model path that exists."
        ) from exc


def resolve_local_embedding_model(model_name):
    if Path(model_name).exists():
        return str(Path(model_name))

    snapshot_path = get_cached_hf_snapshot_path(model_name)
    if snapshot_path:
        return str(snapshot_path)

    return model_name


def get_cached_hf_snapshot_path(model_name):
    safe_name = model_name.replace("/", "--")
    model_root = HF_CACHE_ROOT / f"models--{safe_name}"
    refs_main = model_root / "refs" / "main"
    if refs_main.exists():
        revision = refs_main.read_text(encoding="utf-8").strip()
        snapshot_dir = model_root / "snapshots" / revision
        if snapshot_dir.exists():
            return snapshot_dir

    snapshots_dir = model_root / "snapshots"
    if snapshots_dir.exists():
        snapshots = [path for path in snapshots_dir.iterdir() if path.is_dir()]
        if snapshots:
            snapshots.sort(key=lambda path: path.stat().st_mtime, reverse=True)
            return snapshots[0]

    return None


@lru_cache(maxsize=4)
def get_llm(model_name):
    return Ollama(model=model_name)


def get_ollama_base_url():
    raw = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").strip()
    if not raw.startswith(("http://", "https://")):
        raw = f"http://{raw}"
    return raw.rstrip("/")


def normalize_model_name(model_name):
    return str(model_name).split(":", 1)[0].strip()


def get_ollama_status():
    base_url = get_ollama_base_url()
    tags_url = f"{base_url}/api/tags"
    try:
        with urlopen(tags_url, timeout=1.5) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, ValueError):
        return {
            "available": False,
            "installed_models": [],
            "installed_display_names": [],
            "host": base_url,
        }

    models = payload.get("models", [])
    display_names = [model.get("name", "") for model in models if model.get("name")]
    installed_models = sorted({normalize_model_name(name) for name in display_names if name})
    return {
        "available": True,
        "installed_models": installed_models,
        "installed_display_names": sorted(display_names),
        "host": base_url,
    }


def ensure_ollama_model_available(model_name):
    status = get_ollama_status()
    if not status["available"]:
        raise OllamaSetupError(
            f"Ollama could not be reached at {status['host']}. Start Ollama and try again."
        )

    normalized_model = normalize_model_name(model_name)
    if normalized_model not in status["installed_models"]:
        installed = ", ".join(status["installed_models"]) or "no installed models"
        raise OllamaSetupError(
            f"The selected Ollama model '{normalized_model}' is not installed locally. "
            f"Installed models: {installed}."
        )


def split_document_by_sections(doc):
    lines = [line.strip() for line in doc.page_content.splitlines()]
    sections = []
    current_heading = doc.metadata.get("section_title", "Page Content")
    current_lines = []

    for line in lines:
        if not line:
            if current_lines and current_lines[-1] != "":
                current_lines.append("")
            continue

        if is_heading(line):
            if current_lines:
                sections.append(
                    build_section_document(doc, current_heading, current_lines)
                )
                current_lines = []
            current_heading = line
            continue

        current_lines.append(line)

    if current_lines:
        sections.append(build_section_document(doc, current_heading, current_lines))

    return sections or [doc]


def build_section_document(source_doc, heading, lines):
    metadata = dict(source_doc.metadata)
    metadata["section_title"] = heading
    content = "\n".join(lines).strip()
    if heading and heading != "Page Content":
        content = f"{heading}\n{content}"
    return Document(page_content=content, metadata=metadata)


def is_heading(line):
    stripped = line.strip()
    if len(stripped) < 4 or len(stripped) > 80:
        return False
    if stripped.endswith((".", ",", ";", ":")) and not stripped.endswith(":"):
        return False
    if re.match(r"^\d+(\.\d+)*\s+[A-Z].*", stripped):
        return True
    if stripped.isupper() and any(char.isalpha() for char in stripped):
        return True
    words = stripped.replace(":", "").split()
    title_case_ratio = sum(word[:1].isupper() for word in words) / max(len(words), 1)
    return title_case_ratio > 0.8 and len(words) <= 8


def retrieve_ranked_documents(vector_store, query, config=None):
    config = normalize_config(config)
    candidates = vector_store.similarity_search_with_relevance_scores(
        query,
        k=config["retrieval_candidates"],
    )
    reranked = rerank_documents(query, candidates)
    return [item.document for item in reranked[: config["final_sources"]]]


def rerank_documents(query, candidates):
    query_terms = normalize_terms(query)
    ranked = []

    for doc, vector_score in candidates:
        content_terms = normalize_terms(doc.page_content)
        overlap = len(query_terms & content_terms)
        overlap_score = overlap / max(len(query_terms), 1)
        section_bonus = 0.08 if doc.metadata.get("section_title") else 0.0
        final_score = (vector_score * 0.7) + (overlap_score * 0.22) + section_bonus

        metadata = dict(doc.metadata)
        metadata["vector_score"] = round(float(vector_score), 4)
        metadata["keyword_overlap"] = round(float(overlap_score), 4)
        metadata["rerank_score"] = round(float(final_score), 4)
        ranked.append(
            SimpleNamespace(
                score=final_score,
                document=Document(page_content=doc.page_content, metadata=metadata),
            )
        )

    ranked.sort(key=lambda item: item.score, reverse=True)
    return ranked


def normalize_terms(text):
    return {
        token
        for token in re.findall(r"[a-zA-Z0-9]{4,}", text.lower())
    }


def assess_evidence(ranked_docs, config=None):
    config = normalize_config(config)
    if not ranked_docs:
        return {
            "support_level": "weak",
            "message": "No relevant supporting context was retrieved from the indexed PDFs.",
            "top_score": 0.0,
            "average_score": 0.0,
            "source_count": 0,
            "distinct_files": 0,
        }

    scores = [float(doc.metadata.get("rerank_score", 0.0)) for doc in ranked_docs]
    top_score = max(scores)
    average_score = sum(scores) / len(scores)
    distinct_files = len({doc.metadata.get("source_name", "Uploaded PDF") for doc in ranked_docs})

    if top_score < config["guardrail_min_score"] or average_score < (config["guardrail_min_score"] * 0.85):
        support_level = "weak"
        message = "The retrieved evidence is limited, so the answer may be incomplete or uncertain."
    elif top_score >= config["guardrail_strong_score"] and distinct_files >= 2:
        support_level = "strong"
        message = "The answer is supported by multiple strong retrieval matches."
    else:
        support_level = "moderate"
        message = "The answer is grounded in the retrieved PDFs, but some details may need verification."

    return {
        "support_level": support_level,
        "message": message,
        "top_score": round(top_score, 4),
        "average_score": round(average_score, 4),
        "source_count": len(ranked_docs),
        "distinct_files": distinct_files,
    }


def build_prompt(query, chat_history, ranked_docs, evidence_summary=None):
    evidence_summary = evidence_summary or assess_evidence(ranked_docs, DEFAULT_CONFIG)
    history_lines = []
    for user_msg, bot_msg in chat_history[-4:]:
        history_lines.append(f"User: {user_msg}")
        history_lines.append(f"Assistant: {bot_msg}")

    context_blocks = []
    for index, doc in enumerate(ranked_docs, start=1):
        file_name = doc.metadata.get("source_name", "Uploaded PDF")
        page_number = doc.metadata.get("page", 0) + 1
        section_title = doc.metadata.get("section_title", "Page Content")
        context_blocks.append(
            f"[Source {index}] File: {file_name} | Page: {page_number} | Section: {section_title}\n"
            f"{doc.page_content}"
        )

    history_text = "\n".join(history_lines) if history_lines else "No prior conversation."
    context_text = "\n\n".join(context_blocks) if context_blocks else "No relevant context found."

    return (
        "You are answering questions about uploaded PDFs.\n"
        "Use only the provided context. If the context is weak or incomplete, say so clearly.\n"
        "Do not guess beyond the retrieved evidence.\n"
        "If evidence support is weak, explicitly say that the documents do not support a confident answer.\n"
        "If the question requires synthesis, cite that it comes from multiple retrieved sources.\n\n"
        f"Evidence assessment: {evidence_summary['support_level']} support. {evidence_summary['message']}\n\n"
        f"Conversation history:\n{history_text}\n\n"
        f"Context:\n{context_text}\n\n"
        f"Question: {query}\n\n"
        "Answer in a concise helpful way and ground the answer in the provided context."
    )


def get_vector_store_path(document_set_id):
    return VECTOR_STORE_ROOT / document_set_id


def get_collection_name(document_set_id):
    return f"pdf_reader_{document_set_id[:32]}"


def has_persisted_store(document_set_id):
    persist_directory = get_vector_store_path(document_set_id)
    return persist_directory.exists() and any(persist_directory.iterdir())


def get_cache_metadata_path(document_set_id):
    return get_vector_store_path(document_set_id) / CACHE_METADATA_FILE


def write_cache_metadata(document_set_id, documents, config=None):
    config = normalize_config(config)
    persist_directory = get_vector_store_path(document_set_id)
    persist_directory.mkdir(parents=True, exist_ok=True)

    source_names = sorted(
        {
            str(doc.metadata.get("source_name", "Uploaded PDF"))
            for doc in documents
        }
    )
    section_count = len(
        {
            doc.metadata.get("section_title")
            for doc in documents
            if doc.metadata.get("section_title")
        }
    )
    source_page_counts = {}
    source_file_sizes = {}
    for doc in documents:
        source_name = str(doc.metadata.get("source_name", "Uploaded PDF"))
        page_count = doc.metadata.get("source_page_count")
        file_size = doc.metadata.get("source_file_size")
        if page_count is not None:
            source_page_counts[source_name] = max(
                int(page_count),
                source_page_counts.get(source_name, 0),
            )
        if file_size is not None:
            source_file_sizes[source_name] = int(file_size)
    timestamp = utc_now_iso()
    metadata = {
        "document_set_id": document_set_id,
        "source_names": source_names,
        "chunk_count": len(documents),
        "section_count": section_count,
        "total_pages": sum(source_page_counts.values()),
        "source_page_counts": source_page_counts,
        "source_file_sizes": source_file_sizes,
        "config": get_index_config(config),
        "created_at": timestamp,
        "last_accessed_at": timestamp,
    }
    get_cache_metadata_path(document_set_id).write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )
    return metadata


def read_cache_metadata(document_set_id):
    metadata_path = get_cache_metadata_path(document_set_id)
    if not metadata_path.exists():
        return None
    return json.loads(metadata_path.read_text(encoding="utf-8"))


def touch_cache_metadata(document_set_id):
    metadata = read_cache_metadata(document_set_id) or {"document_set_id": document_set_id}
    metadata["last_accessed_at"] = utc_now_iso()
    metadata.setdefault("created_at", metadata["last_accessed_at"])
    get_cache_metadata_path(document_set_id).write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )
    return metadata


def list_cache_entries():
    entries = []
    if not VECTOR_STORE_ROOT.exists():
        return entries

    for cache_dir in VECTOR_STORE_ROOT.iterdir():
        if not cache_dir.is_dir():
            continue
        metadata = read_cache_metadata(cache_dir.name) or {}
        entries.append(
            {
                "document_set_id": cache_dir.name,
                "path": str(cache_dir),
                "source_names": metadata.get("source_names", []),
                "chunk_count": metadata.get("chunk_count"),
                "section_count": metadata.get("section_count"),
                "total_pages": metadata.get("total_pages"),
                "created_at": metadata.get("created_at"),
                "last_accessed_at": metadata.get("last_accessed_at"),
            }
        )

    entries.sort(key=lambda item: item.get("last_accessed_at") or "", reverse=True)
    return entries


def clear_cache(document_set_id=None):
    if document_set_id:
        target = get_vector_store_path(document_set_id)
        if not target.exists():
            return 0
        remove_cache_directory(target)
        return 1

    if not VECTOR_STORE_ROOT.exists():
        return 0

    removed = 0
    for cache_dir in VECTOR_STORE_ROOT.iterdir():
        if cache_dir.is_dir():
            remove_cache_directory(cache_dir)
            removed += 1
    return removed


def remove_cache_directory(path, attempts=4, delay_seconds=0.2):
    last_error = None
    for attempt in range(attempts):
        try:
            shutil.rmtree(path)
            return
        except PermissionError as exc:
            last_error = exc
            gc.collect()
            if attempt < attempts - 1:
                time.sleep(delay_seconds)
    if last_error is not None:
        raise last_error


def cleanup_stale_caches(max_age_days=STALE_CACHE_DAYS, exclude_document_set_id=None):
    removed = 0
    cutoff = datetime.now(timezone.utc) - timedelta(days=max_age_days)
    for entry in list_cache_entries():
        if exclude_document_set_id and entry["document_set_id"] == exclude_document_set_id:
            continue
        last_accessed = parse_iso_datetime(entry.get("last_accessed_at"))
        if last_accessed and last_accessed < cutoff:
            removed += clear_cache(entry["document_set_id"])
    return removed


def utc_now_iso():
    return datetime.now(timezone.utc).isoformat()


def parse_iso_datetime(value):
    if not value:
        return None
    return datetime.fromisoformat(value)


def normalize_config(config=None):
    merged = dict(DEFAULT_CONFIG)
    if config:
        merged.update(config)
    return merged


def get_index_config(config=None):
    config = normalize_config(config)
    return {
        "embedding_model": config["embedding_model"],
        "chunk_size": config["chunk_size"],
        "chunk_overlap": config["chunk_overlap"],
    }


def process_file(documents):
    chain, _ = build_conversation_chain("default", documents, DEFAULT_CONFIG)
    return chain
