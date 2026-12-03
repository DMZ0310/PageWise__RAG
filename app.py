import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from htmlTemplates import css
from pdf_utils import build_document_set_id, display_pdf, load_documents
from rag import (
    DEFAULT_CONFIG,
    EmbeddingSetupError,
    OllamaSetupError,
    build_conversation_chain,
    cleanup_stale_caches,
    clear_cache,
    get_ollama_status,
    get_index_config,
    has_persisted_store,
    list_cache_entries,
    normalize_model_name,
)
from ui import (
    handle_userinput,
    initialize_session_state,
    render_active_source_focus,
    render_cache_card,
    render_chat_history,
    render_evidence_panel,
    render_empty_state,
    render_settings_controls,
    render_status_card,
    render_viewer_header,
)


class StoredUpload:
    def __init__(self, name, content):
        self.name = name
        self._content = content

    def getvalue(self):
        return self._content

    def seek(self, position):
        return None

    def read(self):
        return self._content


def serialize_uploads(pdf_docs):
    return [
        {"name": pdf_doc.name, "content": pdf_doc.getvalue()}
        for pdf_doc in (pdf_docs or [])
    ]


def restore_uploads(serialized_docs):
    return [
        StoredUpload(item["name"], item["content"])
        for item in (serialized_docs or [])
    ]


def clear_active_workspace_state():
    st.session_state.status_notice = None
    st.session_state.conversation = None
    st.session_state.document_set_id = None
    st.session_state.latest_sources = []
    st.session_state.active_source_id = None
    st.session_state.active_source_preview = None
    st.session_state.latest_evidence_summary = None
    st.session_state.stored_pdf_docs = []
    st.session_state.viewer_file_name = None
    st.session_state.viewer_page_number = 1

def main():
    load_dotenv()
    st.set_page_config(
        layout="wide",
        page_title="Pagewise",
        page_icon=":books:",
    )

    st.write(css, unsafe_allow_html=True)
    initialize_session_state()
    cleanup_stale_caches(exclude_document_set_id=st.session_state.document_set_id)
    st.session_state.ollama_status = get_ollama_status()
    current_processing_config = st.session_state.processing_config or dict(DEFAULT_CONFIG)
    st.session_state.processing_config = current_processing_config
    stored_pdf_docs = restore_uploads(st.session_state.stored_pdf_docs)

    has_ready_index = st.session_state.conversation is not None
    has_chat = bool(st.session_state.chat_history)
    app_state = "chatting" if has_chat else ("ready" if has_ready_index else "setup")
    col1, col2 = st.columns([1.06, 0.94] if app_state == "setup" else [1.0, 1.0])
    ollama_status = st.session_state.ollama_status or {"available": False, "installed_models": []}
    selected_model = current_processing_config.get("llm_model", DEFAULT_CONFIG["llm_model"])
    model_ready = (
        ollama_status.get("available")
        and normalize_model_name(selected_model) in set(ollama_status.get("installed_models", []))
    )

    if app_state == "setup":
        col1.markdown(
            """
            <div class="workspace-header">
                <div class="workspace-brand">
                    <span class="workspace-logo" aria-hidden="true">
                        <span class="workspace-logo-page workspace-logo-page-back"></span>
                        <span class="workspace-logo-page workspace-logo-page-mid"></span>
                        <span class="workspace-logo-page workspace-logo-page-front"></span>
                    </span>
                    <div class="workspace-title-block">
                        <div class="workspace-title">Pagewise</div>
                        <div class="workspace-subtitle">Ask questions across your PDFs and inspect the evidence.</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        col1.markdown(
            """
            <div class="workspace-header compact">
                <div class="workspace-brand">
                    <span class="workspace-logo" aria-hidden="true">
                        <span class="workspace-logo-page workspace-logo-page-back"></span>
                        <span class="workspace-logo-page workspace-logo-page-mid"></span>
                        <span class="workspace-logo-page workspace-logo-page-front"></span>
                    </span>
                    <div class="workspace-title-block">
                        <div class="workspace-title">Pagewise</div>
                        <div class="workspace-subtitle">Documents indexed and ready.</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    processing_status_slot = col1.empty()
    processing_result_slot = col1.empty()
    processing_progress_slot = col1.empty()
    processing_detail_slot = col1.empty()
    model_status_slot = col1.empty()

    if not ollama_status.get("available"):
        render_status_card(
            model_status_slot,
            "Local Model Offline",
            "Ollama is not reachable. Start Ollama to enable chat and local model selection.",
        )
    elif not model_ready:
        installed = ", ".join(ollama_status.get("installed_models", [])) or "none"
        render_status_card(
            model_status_slot,
            "Model Not Installed",
            f"The selected model '{selected_model}' is not installed locally. Installed models: {installed}.",
        )
    else:
        model_status_slot.empty()

    if app_state != "setup":
        source_count = len(st.session_state.latest_sources)
        model_name = current_processing_config.get("llm_model", DEFAULT_CONFIG["llm_model"])
        col1.markdown(
            f"""
            <div class="status-strip">
                <span class="status-chip">{'Ready for questions' if app_state == 'ready' else 'Chat active'}</span>
                <span class="status-chip">{model_name}</span>
                <span class="status-chip">{source_count if source_count else 'Evidence'} ready</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    full_ingest_open = app_state == "setup"
    if full_ingest_open:
        col1.markdown(
            """
            <div class="ingest-card">
                <div class="section-title">Documents</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        ingest_box = col1.container(border=True)
        pdf_docs = ingest_box.file_uploader(
            "Upload one or more PDFs",
            type="pdf",
            accept_multiple_files=True,
            label_visibility="collapsed",
        )
        has_uploads = bool(pdf_docs)
        if pdf_docs:
            file_label = "file" if len(pdf_docs) == 1 else "files"
            selected_files = "".join(
                f'<span class="selection-chip">{pdf_doc.name}</span>' for pdf_doc in pdf_docs
            )
            ingest_box.markdown(
                f"""
                <div class="selection-card ingest-selection">
                    <div class="selection-title">{len(pdf_docs)} {file_label} selected</div>
                    <div class="selection-file-list">{selected_files}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        process_clicked = ingest_box.button(
            f"Process {len(pdf_docs)} PDF{'s' if pdf_docs and len(pdf_docs) != 1 else ''}"
            if pdf_docs
            else "Process PDFs",
            use_container_width=True,
        )
    else:
        with col1.expander("Documents", expanded=False):
            st.markdown(
                f"""
                <div class="selection-card compact-selection post-process-selection">
                    <div class="selection-title">Documents loaded</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            pdf_docs = st.file_uploader(
                "Update documents",
                type="pdf",
                accept_multiple_files=True,
            )
            has_uploads = bool(pdf_docs)
            if pdf_docs:
                file_label = "file" if len(pdf_docs) == 1 else "files"
                selected_files = "".join(
                    f'<span class="selection-chip">{pdf_doc.name}</span>' for pdf_doc in pdf_docs
                )
                st.markdown(
                    f"""
                    <div class="selection-card compact-selection">
                        <div class="selection-title">{len(pdf_docs)} {file_label} selected</div>
                        <div class="selection-file-list">{selected_files}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            process_clicked = st.button(
                f"Reprocess {len(pdf_docs)} PDF{'s' if pdf_docs and len(pdf_docs) != 1 else ''}"
                if pdf_docs
                else "Reprocess PDFs",
                use_container_width=True,
            )

    active_pdf_docs = pdf_docs or stored_pdf_docs

    cache_entries = list_cache_entries()
    if st.session_state.chat_history:
        latest_question = st.session_state.chat_history[-1][0].strip()
        conversation_summary = (
            latest_question[:44] + "..."
            if len(latest_question) > 44
            else latest_question
        )
    else:
        conversation_summary = "Ask about the uploaded documents and inspect the cited evidence."

    chat_container = col1.container(border=True)
    chat_container.markdown(
        f'<div class="chat-state-marker {"chat-ready-state" if app_state != "setup" else "chat-setup-state"}"></div>',
        unsafe_allow_html=True,
    )
    chat_container.markdown(
        f"""
        <div class="chat-shell-header">
            <div class="section-title">Chat</div>
            <p>{conversation_summary}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    chat_panel = chat_container.empty()
    chat_feedback_slot = chat_container.empty()
    chat_container.markdown('<div class="composer-shell-marker"></div>', unsafe_allow_html=True)
    with chat_container.form("chat_form", clear_on_submit=True):
        composer_cols = st.columns([7.6, 2.1, 2.1])
        user_question = composer_cols[0].text_area(
            "Chat message",
            key="chat_input",
            placeholder=(
                "What is this document about?"
                if has_ready_index and model_ready
                else "Upload and process PDFs to start chatting"
            ),
            label_visibility="collapsed",
            disabled=not has_ready_index or not model_ready,
            height=68,
        )
        ask_clicked = composer_cols[1].form_submit_button(
            "Send",
            use_container_width=True,
            disabled=not has_ready_index or not model_ready,
        )
        clear_clicked = composer_cols[2].form_submit_button(
            "Reset",
            use_container_width=True,
            disabled=not has_chat,
        )

    components.html(
        """
        <script>
        const bindComposerShortcut = () => {
          const doc = window.parent.document;
          const textarea = doc.querySelector('textarea[aria-label="Chat message"]');
          if (!textarea || textarea.dataset.pagewiseBound === "true") {
            return;
          }

          textarea.dataset.pagewiseBound = "true";
          textarea.addEventListener("keydown", (event) => {
            if (event.key !== "Enter" || event.shiftKey) {
              return;
            }

            event.preventDefault();
            const form = textarea.closest('form');
            if (!form) {
              return;
            }

            const buttons = Array.from(form.querySelectorAll('button'));
            const sendButton = buttons.find((button) => button.textContent.trim() === "Send");
            if (sendButton && !sendButton.disabled) {
              sendButton.click();
            }
          });
        };

        bindComposerShortcut();
        const observer = new MutationObserver(bindComposerShortcut);
        observer.observe(window.parent.document.body, { childList: true, subtree: true });
        </script>
        """,
        height=0,
    )

    if clear_clicked:
        st.session_state.chat_history = []
        st.session_state.latest_sources = []
        st.session_state.latest_evidence_summary = None
        st.session_state.active_source_id = None
        st.session_state.active_source_preview = None
        st.session_state.viewer_page_number = 1

    with col1.expander("Utilities", expanded=False):
        render_settings_controls(col1)
        render_cache_card(col1, cache_entries)
        show_cache_actions = st.toggle("Show advanced cache actions", value=False)
        if show_cache_actions:
            cache_controls = st.columns([1, 1])
            if cache_controls[0].button("Clear current cache"):
                if st.session_state.document_set_id:
                    current_document_set_id = st.session_state.document_set_id
                    clear_active_workspace_state()
                    try:
                        removed = clear_cache(current_document_set_id)
                        st.session_state.cache_notice = (
                            "Current cache cleared." if removed else "No current cache to clear."
                        )
                    except PermissionError:
                        st.session_state.cache_notice = (
                            "The current cache is still in use. Wait a moment and try clearing it again."
                        )
                    st.rerun()
                else:
                    st.session_state.cache_notice = "Process a PDF set first to create a current cache."
                    st.rerun()
            if cache_controls[1].button("Clear all caches"):
                clear_active_workspace_state()
                try:
                    removed = clear_cache()
                    st.session_state.cache_notice = (
                        f"Cleared {removed} cache(s)." if removed else "No caches to clear."
                    )
                except PermissionError:
                    st.session_state.cache_notice = (
                        "Some caches are still in use. Wait a moment and try clearing them again."
                    )
                st.rerun()

    if st.session_state.status_notice:
        processing_result_slot.success(st.session_state.status_notice)
        st.session_state.status_notice = None
    elif st.session_state.cache_notice:
        processing_result_slot.info(st.session_state.cache_notice)
        st.session_state.cache_notice = None
    else:
        processing_result_slot.empty()

    evidence_tab, document_tab = col2.tabs(["Evidence", "Document"])
    render_evidence_panel(
        evidence_tab,
        st.session_state.latest_evidence_summary,
        st.session_state.latest_sources,
        st.session_state.chat_history[-1][1] if st.session_state.chat_history else "",
    )

    if active_pdf_docs:
        doc_names = [pdf_doc.name for pdf_doc in active_pdf_docs]
        default_name = st.session_state.viewer_file_name
        if default_name not in doc_names:
            default_name = doc_names[0]
        st.session_state.viewer_file_name = default_name
        document_tab.markdown(
            """
            <div class="panel-section-heading">
                <div>
                    <div class="eyebrow">Document</div>
                    <p>Preview and inspect cited pages</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        doc_controls = document_tab.columns([4.8, 1.35])
        selected_name = doc_controls[0].selectbox(
            "Preview document",
            doc_names,
            index=doc_names.index(default_name),
            label_visibility="collapsed",
        )
        if selected_name != st.session_state.viewer_file_name:
            st.session_state.viewer_file_name = selected_name
            st.session_state.active_source_id = None
            st.session_state.active_source_preview = None
            st.session_state.viewer_page_number = 1
        selected_doc = next(pdf for pdf in active_pdf_docs if pdf.name == selected_name)
        displayed_page = (
            st.session_state.viewer_page_number
            if selected_name == st.session_state.viewer_file_name
            else 1
        )
        render_viewer_header(
            document_tab,
            selected_name,
            displayed_page,
        )
        render_active_source_focus(document_tab)
        if doc_controls[1].button(
            "Open PDF" if not st.session_state.viewer_enabled else "Hide PDF",
            key="toggle-pdf-preview",
            use_container_width=True,
        ):
            st.session_state.viewer_enabled = not st.session_state.viewer_enabled
            st.rerun()
        if st.session_state.viewer_enabled:
            display_pdf(selected_doc, document_tab, displayed_page)
        else:
            render_status_card(
                document_tab,
                "Preview Paused",
                "PDF rendering is paused. Open the preview when you need visual inspection.",
            )
    else:
        render_empty_state(document_tab)

    if process_clicked:
        if not pdf_docs:
            col1.warning("Upload at least one PDF before processing.")
            return

        try:
            current_config = st.session_state.processing_config or dict(DEFAULT_CONFIG)
            document_set_id = build_document_set_id(
                pdf_docs,
                get_index_config(current_config),
            )
            progress_bar = processing_progress_slot.progress(
                0.0,
                text="Preparing your documents...",
            )
            render_status_card(
                processing_status_slot,
                "Processing Documents",
                f"Using {current_config['llm_model']} with {current_config['embedding_model']} embeddings.",
            )
            st.session_state.document_set_id = document_set_id
            st.session_state.viewer_page_number = 1
            if has_persisted_store(document_set_id):
                progress_bar.progress(1.0, text="Loaded cached index.")
                conversation, loaded_from_cache = build_conversation_chain(
                    document_set_id,
                    config=current_config,
                )
            else:

                def update_progress(**info):
                    current = info.get("current", 0)
                    total = max(info.get("total", 1), 1)
                    stage = info.get("stage")
                    file_name = info.get("file_name", "PDF")
                    if stage == "loading":
                        progress_bar.progress(
                            min((current - 0.5) / total, 0.9),
                            text=f"Loading {file_name} ({current}/{total})...",
                        )
                    else:
                        page_count = info.get("page_count", 0)
                        progress_bar.progress(
                            min(current / total, 0.92),
                            text=f"Loaded {file_name} with {page_count} page(s).",
                        )
                        processing_detail_slot.caption(
                            f"Indexed input {current} of {total}: {file_name}"
                        )

                all_docs = load_documents(pdf_docs, progress_callback=update_progress)
                progress_bar.progress(0.96, text="Building embeddings and vector index...")
                conversation, loaded_from_cache = build_conversation_chain(
                    document_set_id,
                    all_docs,
                    current_config,
                )
                progress_bar.progress(1.0, text="Index ready.")
            st.session_state.conversation = conversation
            st.session_state.viewer_file_name = pdf_docs[0].name
            st.session_state.viewer_enabled = len(pdf_docs) == 1
            st.session_state.stored_pdf_docs = serialize_uploads(pdf_docs)
        except (EmbeddingSetupError, OllamaSetupError) as exc:
            st.session_state.conversation = None
            col1.error(str(exc))
            if isinstance(exc, EmbeddingSetupError):
                col1.info(
                    "What to do next: connect once so the embedding model can download, "
                    "or switch to a model that is already cached on this machine."
                )
            return
        except Exception as exc:
            st.session_state.conversation = None
            col1.error(
                "PDF processing failed. Check that the files are valid PDFs and that "
                "the local model stack is installed correctly."
            )
            st.exception(exc)
            return

        st.session_state.status_notice = "All PDFs processed!"
        processing_status_slot.empty()
        processing_detail_slot.empty()
        st.rerun()

    submitted_prompt = user_question.strip() if ask_clicked else ""
    if ask_clicked:
        if submitted_prompt:
            handle_userinput(submitted_prompt, chat_panel, evidence_tab, chat_feedback_slot)
        else:
            col1.warning("Enter a question before asking.")
            render_chat_history(chat_panel)
    elif st.session_state.conversation is None:
        render_chat_history(chat_panel)
    else:
        render_chat_history(chat_panel)


if __name__ == "__main__":
    main()
