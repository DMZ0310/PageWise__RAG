from html import escape


def highlight_text(text, answer):
    text = escape(text)
    keywords = [word.strip(".,:;!?()[]{}\"'") for word in answer.split()[:8]]
    for word in keywords:
        if len(word) < 4:
            continue
        safe_word = escape(word)
        text = text.replace(
            safe_word,
            f"<mark>{safe_word}</mark>",
        )
    return text


def build_source_entries(documents):
    entries = []
    seen = set()

    for doc in documents[:4]:
        file_name = doc.metadata.get("source_name", "Uploaded PDF")
        page_index = doc.metadata.get("page", 0)
        key = (file_name, page_index, doc.page_content[:120])
        if key in seen:
            continue

        seen.add(key)
        entries.append(
            {
                "source_id": f"{file_name}:{page_index}:{len(entries)}",
                "file_name": file_name,
                "page_index": page_index,
                "page_number": page_index + 1,
                "section_title": doc.metadata.get("section_title", "Page Content"),
                "vector_score": doc.metadata.get("vector_score"),
                "keyword_overlap": doc.metadata.get("keyword_overlap"),
                "rerank_score": doc.metadata.get("rerank_score"),
                "snippet": doc.page_content[:280],
                "preview": doc.page_content[:700],
            }
        )

    return entries


def format_support_label(evidence_summary):
    if not evidence_summary:
        return "Unknown support"

    support_level = evidence_summary.get("support_level", "unknown").capitalize()
    top_score = evidence_summary.get("top_score")
    if top_score is None:
        return f"{support_level} support"
    return f"{support_level} support ({top_score:.2f})"
