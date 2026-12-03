from html import escape

import streamlit as st

from htmlTemplates import bot_template, user_template
from rag import DEFAULT_CONFIG, EMBEDDING_MODEL_OPTIONS, LLM_MODEL_OPTIONS, normalize_model_name
from source_utils import build_source_entries, format_support_label, highlight_text


def initialize_session_state():
    if "conversation" not in st.session_state:
        st.session_state.conversation = None
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "N" not in st.session_state:
        st.session_state.N = 0
    if "document_set_id" not in st.session_state:
        st.session_state.document_set_id = None
    if "viewer_file_name" not in st.session_state:
        st.session_state.viewer_file_name = None
    if "viewer_page_number" not in st.session_state:
        st.session_state.viewer_page_number = 1
    if "latest_sources" not in st.session_state:
        st.session_state.latest_sources = []
    if "active_source_id" not in st.session_state:
        st.session_state.active_source_id = None
    if "active_source_preview" not in st.session_state:
        st.session_state.active_source_preview = None
    if "cache_notice" not in st.session_state:
        st.session_state.cache_notice = None
    if "status_notice" not in st.session_state:
        st.session_state.status_notice = None
    if "processing_config" not in st.session_state:
        st.session_state.processing_config = dict(DEFAULT_CONFIG)
    if "viewer_enabled" not in st.session_state:
        st.session_state.viewer_enabled = False
    if "latest_evidence_summary" not in st.session_state:
        st.session_state.latest_evidence_summary = None
    if "ollama_status" not in st.session_state:
        st.session_state.ollama_status = None
    if "stored_pdf_docs" not in st.session_state:
        st.session_state.stored_pdf_docs = []


def handle_userinput(query, chat_slot, evidence_col, feedback_slot=None):
    if st.session_state.conversation is None:
        chat_slot.warning("Please upload and process a PDF first.")
        return

    try:
        if feedback_slot is not None:
            render_status_card(
                feedback_slot,
                "Thinking",
                "Searching your indexed documents and preparing a grounded answer.",
            )
        response = st.session_state.conversation(
            {
                "question": query,
                "chat_history": st.session_state.chat_history,
            }
        )
    except Exception as exc:
        if feedback_slot is not None:
            feedback_slot.empty()
        chat_slot.error(describe_chat_error(exc))
        if should_show_exception_details(exc):
            st.exception(exc)
        return

    answer = response.get("answer", "No response generated.")
    render_pending_exchange(query, chat_slot)
    render_streamed_answer(answer, chat_slot)

    st.session_state.chat_history.append((query, answer))

    docs = response.get("source_documents", [])
    sources = build_source_entries(docs)
    evidence_summary = response.get("evidence_summary")
    st.session_state.latest_sources = sources
    st.session_state.latest_evidence_summary = evidence_summary

    if sources:
        activate_source(sources[0])

    render_chat_history(chat_slot)
    if feedback_slot is not None:
        feedback_slot.empty()


def render_streamed_answer(answer, chat_slot):
    streamed_text = ""
    placeholder = chat_slot.empty()
    for word in answer.split():
        streamed_text += word + " "
        placeholder.markdown(
            format_message_html(bot_template, streamed_text),
            unsafe_allow_html=True,
        )


def render_pending_exchange(query, chat_slot):
    chat_slot.empty()
    with chat_slot.container():
        for user_msg, bot_msg in st.session_state.chat_history:
            st.write(
                format_message_html(user_template, user_msg),
                unsafe_allow_html=True,
            )
            st.write(
                format_message_html(bot_template, bot_msg),
                unsafe_allow_html=True,
            )
        st.write(
            format_message_html(user_template, query),
            unsafe_allow_html=True,
        )


def render_chat_history(chat_slot):
    chat_slot.empty()
    with chat_slot.container():
        if not st.session_state.chat_history:
            st.markdown(
                """
                <div class="chat-empty-state">
                    <p>Upload and process a PDF to start chatting.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            return
        for user_msg, bot_msg in st.session_state.chat_history:
            st.write(
                format_message_html(user_template, user_msg),
                unsafe_allow_html=True,
            )
            st.write(
                format_message_html(bot_template, bot_msg),
                unsafe_allow_html=True,
            )


def format_message_html(template, message):
    return template.replace("{{MSG}}", escape(message))


def describe_chat_error(exc):
    message = str(exc).strip().lower()
    if isinstance(exc, ValueError) and "ollama" in message:
        return (
            "The local LLM request failed. Make sure Ollama is running and that the "
            "selected model is installed locally, then try again."
        )
    if "ollama" in message:
        return (
            "Ollama could not answer the question. Check that the Ollama app/server is "
            "running and that the selected model is available on this machine."
        )
    if "connection refused" in message or "failed to establish a new connection" in message:
        return (
            "The local model service could not be reached. Start Ollama and retry the question."
        )
    return (
        "The question could not be processed. Make sure Ollama is running and the "
        "selected model is available locally."
    )


def should_show_exception_details(exc):
    message = str(exc).strip().lower()
    known_local_failures = (
        "ollama" in message
        or "connection refused" in message
        or "failed to establish a new connection" in message
    )
    return not known_local_failures


def render_status_card(col, title, body):
    is_thinking = title.strip().lower() == "thinking"
    loading_markup = (
        """
        <div class="thinking-loader" aria-hidden="true">
            <span></span><span></span><span></span>
        </div>
        """
        if is_thinking
        else ""
    )
    body_markup = "" if is_thinking else f'<div class="status-card-body">{escape(body)}</div>'
    col.markdown(
        f"""
        <div class="status-card{' thinking-card' if is_thinking else ''}">
            <div class="eyebrow">{escape(title)}</div>
            {loading_markup}
            {body_markup}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_cache_card(col, cache_entries):
    if not cache_entries:
        col.markdown(
            """
            <div class="utility-card">
                <div class="utility-title">Cache</div>
                <p>No local cache yet.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    latest = cache_entries[0]
    files = ", ".join(latest.get("source_names")[:3]) or "Unknown files"
    if len(latest.get("source_names", [])) > 3:
        files += ", ..."
    chunk_count = latest.get("chunk_count") or 0
    total_pages = latest.get("total_pages") or 0
    col.markdown(
        f"""
        <div class="utility-card">
            <div class="utility-title">Cache</div>
            <p>{len(cache_entries)} cached set(s)</p>
            <p>{files}</p>
            <div class="utility-meta-row">
                <span class="utility-meta-chip">{chunk_count} chunks</span>
                <span class="utility-meta-chip">{total_pages} pages</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_guardrail_banner(col, evidence_summary):
    if not evidence_summary:
        return

    support_level = evidence_summary.get("support_level", "unknown")
    title = format_support_label(evidence_summary)
    body = evidence_summary.get("message", "Evidence quality was not assessed.")
    if support_level == "weak":
        label = "Evidence Warning"
    elif support_level == "moderate":
        label = "Evidence Check"
    else:
        label = "Evidence Strength"

    col.markdown(
        f"""
        <div class="utility-card evidence-note">
            <div class="utility-title">{label}</div>
            <p><strong>{title}</strong></p>
            <p>{body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_settings_controls(col):
    ollama_status = st.session_state.get("ollama_status") or {
        "available": False,
        "installed_models": [],
    }
    installed_models = ollama_status.get("installed_models", [])
    if ollama_status.get("available"):
        installed_text = ", ".join(installed_models) if installed_models else "No supported local models found"
        st.caption(f"Local Ollama models: {installed_text}")
    else:
        st.caption("Ollama is offline. Start it to enable local chat models.")

    available_model_options = [
        model for model in LLM_MODEL_OPTIONS if normalize_model_name(model) in installed_models
    ]
    current_model = st.session_state.processing_config["llm_model"]
    if available_model_options:
        if normalize_model_name(current_model) not in {
            normalize_model_name(model) for model in available_model_options
        }:
            current_model = available_model_options[0]
    else:
        current_model = st.session_state.processing_config["llm_model"]

    llm_model = st.selectbox(
        "LLM model",
        available_model_options or [current_model],
        index=(available_model_options or [current_model]).index(current_model),
        disabled=not available_model_options,
    )
    embedding_model = st.selectbox(
        "Embedding model",
        EMBEDDING_MODEL_OPTIONS,
        index=EMBEDDING_MODEL_OPTIONS.index(
            st.session_state.processing_config["embedding_model"]
        ),
    )
    chunk_size = st.slider(
        "Chunk size",
        min_value=400,
        max_value=1600,
        value=st.session_state.processing_config["chunk_size"],
        step=100,
    )
    chunk_overlap = st.slider(
        "Chunk overlap",
        min_value=50,
        max_value=400,
        value=st.session_state.processing_config["chunk_overlap"],
        step=10,
    )
    retrieval_candidates = st.slider(
        "Candidate chunks",
        min_value=4,
        max_value=16,
        value=st.session_state.processing_config["retrieval_candidates"],
        step=1,
    )
    final_sources = st.slider(
        "Answer sources",
        min_value=2,
        max_value=6,
        value=st.session_state.processing_config["final_sources"],
        step=1,
    )
    st.caption("Indexing changes create a new cache.")

    st.session_state.processing_config = {
        "llm_model": llm_model,
        "embedding_model": embedding_model,
        "chunk_size": chunk_size,
        "chunk_overlap": min(chunk_overlap, chunk_size - 50),
        "retrieval_candidates": max(retrieval_candidates, final_sources),
        "final_sources": final_sources,
    }


def render_empty_state(col):
    col.markdown(
        """
        <div class="empty-card">
            <div class="eyebrow">Document</div>
            <p>Upload PDFs to open the document view.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_viewer_header(col, selected_name, page_number=None):
    location = (
        f"Page {page_number}"
        if page_number
        else "No page selected"
    )
    col.markdown(
        f"""
        <div class="viewer-card">
            <div class="eyebrow">Active Document</div>
            <p><strong>{selected_name}</strong></p>
            <p>{location}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_source_evidence(col, sources, answer):
    col.markdown(
        """
        <div class="panel-section-heading">
            <div>
                <div class="section-title">Evidence</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    for source in sources:
        render_source_card(col, source, answer)


def render_evidence_panel(col, evidence_summary=None, sources=None, answer=""):
    sources = sources or []
    if evidence_summary:
        render_guardrail_banner(col, evidence_summary)
    if sources:
        render_source_evidence(col, sources, answer)
    elif not evidence_summary:
        col.markdown(
            """
            <div class="empty-card evidence-empty-state">
                <div class="eyebrow">Evidence</div>
                <p>Ask your first question to populate this evidence workspace.</p>
                <div class="evidence-skeleton">
                    <span class="source-chip">Source</span>
                    <span class="source-chip">Page</span>
                    <span class="source-chip">Confidence</span>
                </div>
                <p class="evidence-empty-caption">Use the chat to ask a grounded question about your uploaded documents.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_source_card(col, source, answer):
    highlighted = highlight_text(source["preview"], answer)
    score_chip = ""
    if source.get("rerank_score") is not None:
        score_chip = (
            f'<span class="source-chip">Confidence {source["rerank_score"]:.2f}</span>'
        )
    is_active = st.session_state.active_source_id == source["source_id"]
    active_class = " active-source" if is_active else ""
    col.markdown(
        f"""
        <div class="source-card{active_class}">
            <div class="source-meta">
                <span class="source-chip">{source["file_name"]}</span>
                <span class="source-chip">Page {source["page_number"]}</span>
                <span class="source-chip">{source["section_title"]}</span>
                {score_chip}
            </div>
            <p>{highlighted}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    button_label = "Viewing this source" if is_active else "Jump to source"
    if col.button(
        button_label,
        key=f"jump-source-{source['source_id']}",
        disabled=is_active,
    ):
        activate_source(source)
        st.rerun()


def render_active_source_focus(col):
    source = get_active_source()
    if not source:
        return

    col.markdown(
        f"""
        <div class="status-card">
            <div class="eyebrow">Source Focus</div>
            <p><strong>{escape(source["file_name"])}</strong> | Page {source["page_number"]} | {escape(source["section_title"])}</p>
            <p>{escape(source["snippet"])}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def activate_source(source):
    st.session_state.active_source_id = source["source_id"]
    st.session_state.viewer_file_name = source["file_name"]
    st.session_state.viewer_page_number = source["page_number"]
    st.session_state.N = source["page_index"]
    st.session_state.active_source_preview = source


def get_active_source():
    if st.session_state.active_source_preview:
        return st.session_state.active_source_preview
    if st.session_state.latest_sources:
        return st.session_state.latest_sources[0]
    return None
