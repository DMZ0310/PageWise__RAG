import unittest
from unittest.mock import MagicMock, patch

import app


class SessionState(dict):
    def __getattr__(self, item):
        return self.get(item)

    def __setattr__(self, key, value):
        self[key] = value


class FakeExpander:
    def __init__(self):
        self.markdown_calls = []
        self.button_map = {}
        self.text_input_value = ""
        self.uploader_value = None
        self.selectbox_value = None

    def empty(self):
        return self

    def markdown(self, *args, **kwargs):
        self.markdown_calls.append((args, kwargs))

    def write(self, *args, **kwargs):
        pass

    def warning(self, *args, **kwargs):
        pass

    def error(self, *args, **kwargs):
        pass

    def text_input(self, *args, **kwargs):
        return self.text_input_value

    def text_area(self, *args, **kwargs):
        return self.text_input_value

    def button(self, label, **kwargs):
        if label.startswith("Process") and "Process" in self.button_map:
            return self.button_map["Process"]
        if label.startswith("Reprocess") and "Process" in self.button_map:
            return self.button_map["Process"]
        return self.button_map.get(label, False)

    def form_submit_button(self, label, **kwargs):
        return self.button(label, **kwargs)

    def file_uploader(self, *args, **kwargs):
        return self.uploader_value

    def selectbox(self, label, options, key=None, index=0, **kwargs):
        return self.selectbox_value or options[0]

    def columns(self, specs):
        return [
            FakeColumn(
                text_input_value=self.text_input_value,
                button_map=self.button_map,
                uploader_value=self.uploader_value,
                selectbox_value=self.selectbox_value,
            )
            for _ in specs
        ]

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return None


class FakeColumn:
    def __init__(self, text_input_value="", button_map=None, uploader_value=None, selectbox_value=None):
        self.text_input_value = text_input_value
        self.button_map = button_map or {}
        self.uploader_value = uploader_value
        self.selectbox_value = selectbox_value
        self.error_messages = []
        self.success_messages = []
        self.warning_messages = []

    def header(self, *args, **kwargs):
        pass

    def markdown(self, *args, **kwargs):
        pass

    def subheader(self, *args, **kwargs):
        pass

    def text_input(self, *args, **kwargs):
        return self.text_input_value

    def text_area(self, *args, **kwargs):
        return self.text_input_value

    def button(self, label, **kwargs):
        if label.startswith("Process") and "Process" in self.button_map:
            return self.button_map["Process"]
        return self.button_map.get(label, False)

    def expander(self, *args, **kwargs):
        return FakeExpander()

    def file_uploader(self, *args, **kwargs):
        return self.uploader_value

    def selectbox(self, label, options, key=None, index=0, **kwargs):
        return self.selectbox_value or options[0]

    def slider(self, label, min_value=None, max_value=None, value=None, step=None):
        return value

    def columns(self, specs):
        return [FakeColumn(button_map=self.button_map) for _ in specs]

    def container(self, border=False):
        return self

    def form(self, *args, **kwargs):
        form = FakeExpander()
        form.button_map = self.button_map
        form.text_input_value = self.text_input_value
        form.uploader_value = self.uploader_value
        form.selectbox_value = self.selectbox_value
        return form

    def tabs(self, labels):
        return [FakeColumn(button_map=self.button_map) for _ in labels]

    def progress(self, *args, **kwargs):
        return self

    def empty(self):
        return self

    def warning(self, message):
        self.warning_messages.append(message)

    def error(self, message):
        self.error_messages.append(message)

    def success(self, message):
        self.success_messages.append(message)

    def caption(self, *args, **kwargs):
        pass

    def form_submit_button(self, label, **kwargs):
        if label.startswith("Process") and "Process" in self.button_map:
            return self.button_map["Process"]
        if label.startswith("Reprocess") and "Process" in self.button_map:
            return self.button_map["Process"]
        return self.button_map.get(label, False)


class FakeUpload:
    def __init__(self, name, content):
        self.name = name
        self._content = content

    def getvalue(self):
        return self._content

    def seek(self, position):
        return None

    def read(self):
        return self._content


class AppIntegrationTests(unittest.TestCase):
    def build_fake_st(self, button_map, uploader_value):
        col1 = FakeColumn(button_map=button_map, uploader_value=uploader_value)
        col2 = FakeColumn(button_map=button_map, uploader_value=uploader_value, selectbox_value=uploader_value[0].name if uploader_value else None)

        fake_st = MagicMock()
        fake_st.session_state = SessionState()
        def columns_side_effect(specs):
            if len(specs) == 2:
                return [col1, col2]
            return [
                FakeColumn(
                    button_map=button_map,
                    uploader_value=uploader_value,
                    selectbox_value=uploader_value[0].name if uploader_value else None,
                )
                for _ in specs
            ]
        fake_st.columns.side_effect = columns_side_effect
        fake_st.file_uploader.side_effect = lambda *args, **kwargs: uploader_value
        fake_st.text_input.side_effect = lambda *args, **kwargs: col1.text_input_value
        fake_st.text_area.side_effect = lambda *args, **kwargs: col1.text_input_value
        def form_submit_button_side_effect(label, **kwargs):
            if label.startswith("Process") and "Process" in button_map:
                return button_map["Process"]
            if label.startswith("Reprocess") and "Process" in button_map:
                return button_map["Process"]
            return button_map.get(label, False)
        fake_st.form_submit_button.side_effect = form_submit_button_side_effect
        fake_st.set_page_config.return_value = None
        fake_st.markdown.return_value = None
        fake_st.write.return_value = None
        fake_st.form.return_value = FakeExpander()
        return fake_st, col1, col2

    @patch("app.render_status_card")
    @patch("app.render_chat_history")
    @patch("app.handle_userinput")
    @patch("app.render_settings_controls")
    @patch("app.render_empty_state")
    @patch("app.initialize_session_state")
    @patch("app.load_dotenv")
    def test_main_only_submits_chat_when_ask_clicked(
        self,
        mock_load_dotenv,
        mock_initialize_session_state,
        mock_render_empty_state,
        mock_render_settings_controls,
        mock_handle_userinput,
        mock_render_chat_history,
        mock_render_status_card,
    ):
        fake_st, _, _ = self.build_fake_st(
            {
                "Clear Chat": False,
                "Ask": False,
                "Clear current cache": False,
                "Clear all caches": False,
                "Process": False,
            },
            uploader_value=None,
        )
        fake_st.rerun.side_effect = AssertionError("rerun should not be called")

        with patch.object(app, "st", fake_st), \
             patch("app.components.html"), \
             patch("app.list_cache_entries", return_value=[]), \
             patch("app.cleanup_stale_caches"), \
             patch("app.render_cache_card"):
            mock_initialize_session_state.side_effect = lambda: fake_st.session_state.update(
                {
                    "conversation": "chain",
                    "chat_history": [],
                    "N": 0,
                    "document_set_id": None,
                    "viewer_file_name": None,
                    "viewer_page_number": 1,
                    "latest_sources": [],
                    "active_source_id": None,
                    "active_source_preview": None,
                    "cache_notice": None,
                    "status_notice": None,
                    "processing_config": None,
                    "chat_input": "What is this PDF about?",
                }
            )
            fake_st.columns.side_effect([1, 1])[0].text_input_value = "What is this PDF about?"
            app.main()

        mock_handle_userinput.assert_not_called()

    @patch("app.render_status_card")
    @patch("app.render_chat_history")
    @patch("app.render_settings_controls")
    @patch("app.render_viewer_header")
    @patch("app.render_active_source_focus")
    @patch("app.display_pdf")
    @patch("app.initialize_session_state")
    @patch("app.load_dotenv")
    def test_main_reuses_cache_without_reloading_documents(
        self,
        mock_load_dotenv,
        mock_initialize_session_state,
        mock_display_pdf,
        mock_render_active_focus,
        mock_render_viewer_header,
        mock_render_settings_controls,
        mock_render_chat_history,
        mock_render_status_card,
    ):
        uploads = [FakeUpload("guide.pdf", b"pdf-bytes")]
        fake_st, col1, _ = self.build_fake_st(
            {
                "Clear Chat": False,
                "Clear current cache": False,
                "Clear all caches": False,
                "Process": True,
            },
            uploads,
        )
        fake_st.rerun.return_value = None

        with patch.object(app, "st", fake_st), \
             patch("app.components.html"), \
             patch("app.list_cache_entries", return_value=[]), \
             patch("app.cleanup_stale_caches"), \
             patch("app.render_cache_card"), \
             patch("app.build_document_set_id", return_value="doc-set"), \
             patch("app.has_persisted_store", return_value=True), \
             patch("app.build_conversation_chain", return_value=("chain", True)) as mock_build_chain, \
             patch("app.load_documents") as mock_load_documents:
            mock_initialize_session_state.side_effect = lambda: fake_st.session_state.update(
                {
                    "conversation": None,
                    "chat_history": [],
                    "N": 0,
                    "document_set_id": None,
                    "viewer_file_name": None,
                    "viewer_page_number": 1,
                    "latest_sources": [],
                    "active_source_id": None,
                    "active_source_preview": None,
                    "cache_notice": None,
                    "status_notice": None,
                    "processing_config": None,
                }
            )
            app.main()

        mock_load_documents.assert_not_called()
        mock_build_chain.assert_called_once()
        self.assertEqual(mock_build_chain.call_args.args[0], "doc-set")
        self.assertEqual(mock_build_chain.call_args.kwargs["config"]["llm_model"], "mistral")
        self.assertEqual(fake_st.session_state.conversation, "chain")
        self.assertEqual(fake_st.session_state.viewer_file_name, "guide.pdf")
        self.assertEqual(fake_st.session_state.status_notice, "All PDFs processed!")
        fake_st.rerun.assert_called_once()

    @patch("app.render_status_card")
    @patch("app.render_chat_history")
    @patch("app.render_settings_controls")
    @patch("app.render_viewer_header")
    @patch("app.render_active_source_focus")
    @patch("app.display_pdf")
    @patch("app.initialize_session_state")
    @patch("app.load_dotenv")
    def test_main_loads_documents_for_fresh_cache_and_multiple_files(
        self,
        mock_load_dotenv,
        mock_initialize_session_state,
        mock_display_pdf,
        mock_render_active_focus,
        mock_render_viewer_header,
        mock_render_settings_controls,
        mock_render_chat_history,
        mock_render_status_card,
    ):
        uploads = [FakeUpload("guide.pdf", b"one"), FakeUpload("appendix.pdf", b"two")]
        fake_st, col1, _ = self.build_fake_st(
            {
                "Clear Chat": False,
                "Clear current cache": False,
                "Clear all caches": False,
                "Process": True,
            },
            uploads,
        )
        fake_st.rerun.return_value = None

        with patch.object(app, "st", fake_st), \
             patch("app.components.html"), \
             patch("app.list_cache_entries", return_value=[]), \
             patch("app.cleanup_stale_caches"), \
             patch("app.render_cache_card"), \
             patch("app.build_document_set_id", return_value="doc-set"), \
             patch("app.has_persisted_store", return_value=False), \
             patch("app.load_documents", return_value=["doc-a", "doc-b"]) as mock_load_documents, \
             patch("app.build_conversation_chain", return_value=("chain", False)) as mock_build_chain:
            mock_initialize_session_state.side_effect = lambda: fake_st.session_state.update(
                {
                    "conversation": None,
                    "chat_history": [],
                    "N": 0,
                    "document_set_id": None,
                    "viewer_file_name": None,
                    "viewer_page_number": 1,
                    "latest_sources": [],
                    "active_source_id": None,
                    "active_source_preview": None,
                    "cache_notice": None,
                    "status_notice": None,
                    "processing_config": None,
                }
            )
            app.main()

        mock_load_documents.assert_called_once()
        self.assertEqual(mock_load_documents.call_args.args[0], uploads)
        self.assertIn("progress_callback", mock_load_documents.call_args.kwargs)
        mock_build_chain.assert_called_once()
        self.assertEqual(mock_build_chain.call_args.args[0], "doc-set")
        self.assertEqual(mock_build_chain.call_args.args[1], ["doc-a", "doc-b"])
        self.assertEqual(mock_build_chain.call_args.args[2]["chunk_size"], 900)
        self.assertEqual(fake_st.session_state.viewer_file_name, "guide.pdf")
        self.assertEqual(fake_st.session_state.status_notice, "All PDFs processed!")
        fake_st.rerun.assert_called_once()

    @patch("app.render_status_card")
    @patch("app.render_chat_history")
    @patch("app.render_settings_controls")
    @patch("app.render_viewer_header")
    @patch("app.render_active_source_focus")
    @patch("app.display_pdf")
    @patch("app.initialize_session_state")
    @patch("app.load_dotenv")
    def test_main_reports_corrupted_pdf_processing_error(
        self,
        mock_load_dotenv,
        mock_initialize_session_state,
        mock_display_pdf,
        mock_render_active_focus,
        mock_render_viewer_header,
        mock_render_settings_controls,
        mock_render_chat_history,
        mock_render_status_card,
    ):
        uploads = [FakeUpload("broken.pdf", b"bad")]
        fake_st, col1, _ = self.build_fake_st(
            {
                "Clear Chat": False,
                "Clear current cache": False,
                "Clear all caches": False,
                "Process": True,
            },
            uploads,
        )

        with patch.object(app, "st", fake_st), \
             patch("app.components.html"), \
             patch("app.list_cache_entries", return_value=[]), \
             patch("app.cleanup_stale_caches"), \
             patch("app.render_cache_card"), \
             patch("app.build_document_set_id", return_value="doc-set"), \
             patch("app.has_persisted_store", return_value=False), \
             patch("app.load_documents", side_effect=RuntimeError("corrupted pdf")):
            mock_initialize_session_state.side_effect = lambda: fake_st.session_state.update(
                {
                    "conversation": None,
                    "chat_history": [],
                    "N": 0,
                    "document_set_id": None,
                    "viewer_file_name": None,
                    "viewer_page_number": 1,
                    "latest_sources": [],
                    "active_source_id": None,
                    "active_source_preview": None,
                    "cache_notice": None,
                    "status_notice": None,
                    "processing_config": None,
                }
            )
            app.main()

        self.assertIsNone(fake_st.session_state.conversation)
        self.assertEqual(len(col1.error_messages), 1)
        fake_st.exception.assert_called_once()


if __name__ == "__main__":
    unittest.main()
