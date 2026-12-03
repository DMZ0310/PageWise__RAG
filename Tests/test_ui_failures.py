import unittest
from unittest.mock import MagicMock, patch

import ui
from htmlTemplates import user_template


class SessionState(dict):
    def __getattr__(self, item):
        return self.get(item)

    def __setattr__(self, key, value):
        self[key] = value


class HandleUserInputFailureTests(unittest.TestCase):
    @patch("ui.st")
    def test_initialize_session_state_adds_ollama_status(self, mock_st):
        mock_st.session_state = SessionState()

        ui.initialize_session_state()

        self.assertIn("ollama_status", mock_st.session_state)

    @patch("ui.st")
    def test_handle_userinput_shows_warning_without_conversation(self, mock_st):
        chat_slot = MagicMock()
        col2 = MagicMock()
        mock_st.session_state = SessionState(conversation=None)

        ui.handle_userinput("What is this?", chat_slot, col2)

        chat_slot.warning.assert_called_once_with("Please upload and process a PDF first.")

    @patch("ui.st")
    def test_handle_userinput_reports_ollama_failure(self, mock_st):
        chat_slot = MagicMock()
        col2 = MagicMock()
        feedback_slot = MagicMock()

        failing_conversation = MagicMock(side_effect=RuntimeError("ollama unavailable"))
        mock_st.session_state = SessionState(
            conversation=failing_conversation,
            chat_history=[],
        )

        ui.handle_userinput("What is this?", chat_slot, col2, feedback_slot)

        chat_slot.error.assert_called_once()
        mock_st.exception.assert_not_called()
        feedback_slot.empty.assert_called_once()
        col2.markdown.assert_not_called()

    @patch("ui.st")
    def test_handle_userinput_hides_traceback_for_known_ollama_value_error(self, mock_st):
        chat_slot = MagicMock()
        col2 = MagicMock()
        feedback_slot = MagicMock()

        failing_conversation = MagicMock(
            side_effect=ValueError("Ollama call failed: model not found")
        )
        mock_st.session_state = SessionState(
            conversation=failing_conversation,
            chat_history=[],
        )

        ui.handle_userinput("What is this?", chat_slot, col2, feedback_slot)

        chat_slot.error.assert_called_once_with(
            "The local LLM request failed. Make sure Ollama is running and that the "
            "selected model is installed locally, then try again."
        )
        mock_st.exception.assert_not_called()
        feedback_slot.empty.assert_called_once()
        col2.markdown.assert_not_called()

    @patch("ui.render_source_evidence")
    @patch("ui.render_guardrail_banner")
    @patch("ui.build_source_entries", return_value=[])
    @patch("ui.render_streamed_answer")
    @patch("ui.st")
    def test_handle_userinput_renders_user_message_before_streaming_answer(
        self,
        mock_st,
        mock_render_streamed_answer,
        mock_build_source_entries,
        mock_render_guardrail_banner,
        mock_render_source_evidence,
    ):
        chat_slot = MagicMock()
        chat_context = MagicMock()
        chat_slot.container.return_value.__enter__.return_value = chat_context
        chat_slot.container.return_value.__exit__.return_value = None
        col2 = MagicMock()
        feedback_slot = MagicMock()

        mock_st.session_state = SessionState(
            conversation=MagicMock(
                return_value={
                    "answer": "It is a resume.",
                    "source_documents": [],
                    "evidence_summary": None,
                }
            ),
            chat_history=[],
            latest_sources=[],
            latest_evidence_summary=None,
        )

        ui.handle_userinput("What is this PDF about?", chat_slot, col2, feedback_slot)

        chat_slot.empty.assert_called()
        feedback_slot.markdown.assert_called()
        feedback_slot.empty.assert_called_once()
        self.assertEqual(
            mock_st.write.call_args_list[0],
            unittest.mock.call(
                ui.format_message_html(user_template, "What is this PDF about?"),
                unsafe_allow_html=True,
            ),
        )
        mock_render_streamed_answer.assert_called_once_with("It is a resume.", chat_slot)


if __name__ == "__main__":
    unittest.main()
