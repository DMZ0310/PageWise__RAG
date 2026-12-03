import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from pdf_utils import build_document_set_id, load_documents


class FakeUpload:
    def __init__(self, name, content):
        self.name = name
        self._content = content

    def getvalue(self):
        return self._content


class BuildDocumentSetIdTests(unittest.TestCase):
    def test_same_inputs_produce_same_id(self):
        docs = [FakeUpload("a.pdf", b"123"), FakeUpload("b.pdf", b"456")]

        first = build_document_set_id(docs)
        second = build_document_set_id(docs)

        self.assertEqual(first, second)

    def test_different_content_changes_id(self):
        first = build_document_set_id([FakeUpload("a.pdf", b"123")])
        second = build_document_set_id([FakeUpload("a.pdf", b"999")])

        self.assertNotEqual(first, second)

    def test_index_config_changes_id(self):
        docs = [FakeUpload("a.pdf", b"123")]

        first = build_document_set_id(docs, {"chunk_size": 800, "embedding_model": "a"})
        second = build_document_set_id(docs, {"chunk_size": 900, "embedding_model": "a"})

        self.assertNotEqual(first, second)


class LoadDocumentsTests(unittest.TestCase):
    @patch("pdf_utils.os.remove")
    @patch("pdf_utils.PyPDFLoader")
    @patch("pdf_utils.NamedTemporaryFile")
    def test_load_documents_tags_source_name_and_cleans_up(
        self,
        mock_tempfile,
        mock_loader_cls,
        mock_remove,
    ):
        temp_context = MagicMock()
        temp_file = MagicMock()
        temp_file.name = "temp-a.pdf"
        temp_context.__enter__.return_value = temp_file
        temp_context.__exit__.return_value = None
        mock_tempfile.return_value = temp_context

        loaded_doc = SimpleNamespace(page_content="hello", metadata={})
        loader = MagicMock()
        loader.load.return_value = [loaded_doc]
        mock_loader_cls.return_value = loader

        docs = load_documents([FakeUpload("guide.pdf", b"pdf bytes")])

        temp_file.write.assert_called_once_with(b"pdf bytes")
        mock_loader_cls.assert_called_once_with("temp-a.pdf")
        mock_remove.assert_called_once_with("temp-a.pdf")
        self.assertEqual(docs[0].metadata["source_name"], "guide.pdf")

    @patch("pdf_utils.os.remove")
    @patch("pdf_utils.PyPDFLoader")
    @patch("pdf_utils.NamedTemporaryFile")
    def test_load_documents_cleans_up_when_loader_fails(
        self,
        mock_tempfile,
        mock_loader_cls,
        mock_remove,
    ):
        temp_context = MagicMock()
        temp_file = MagicMock()
        temp_file.name = "temp-b.pdf"
        temp_context.__enter__.return_value = temp_file
        temp_context.__exit__.return_value = None
        mock_tempfile.return_value = temp_context

        loader = MagicMock()
        loader.load.side_effect = RuntimeError("boom")
        mock_loader_cls.return_value = loader

        with self.assertRaises(RuntimeError):
            load_documents([FakeUpload("broken.pdf", b"pdf bytes")])

        mock_remove.assert_called_once_with("temp-b.pdf")

    @patch("pdf_utils.os.remove")
    @patch("pdf_utils.PyPDFLoader")
    @patch("pdf_utils.NamedTemporaryFile")
    def test_load_documents_supports_multiple_uploaded_files(
        self,
        mock_tempfile,
        mock_loader_cls,
        mock_remove,
    ):
        contexts = []
        for name in ["temp-a.pdf", "temp-b.pdf"]:
            temp_context = MagicMock()
            temp_file = MagicMock()
            temp_file.name = name
            temp_context.__enter__.return_value = temp_file
            temp_context.__exit__.return_value = None
            contexts.append(temp_context)
        mock_tempfile.side_effect = contexts

        first_doc = SimpleNamespace(page_content="one", metadata={})
        second_doc = SimpleNamespace(page_content="two", metadata={})

        first_loader = MagicMock()
        first_loader.load.return_value = [first_doc]
        second_loader = MagicMock()
        second_loader.load.return_value = [second_doc]
        mock_loader_cls.side_effect = [first_loader, second_loader]

        docs = load_documents(
            [
                FakeUpload("guide.pdf", b"first bytes"),
                FakeUpload("appendix.pdf", b"second bytes"),
            ]
        )

        self.assertEqual(len(docs), 2)
        self.assertEqual(docs[0].metadata["source_name"], "guide.pdf")
        self.assertEqual(docs[1].metadata["source_name"], "appendix.pdf")
        mock_remove.assert_any_call("temp-a.pdf")
        mock_remove.assert_any_call("temp-b.pdf")

    @patch("pdf_utils.os.remove")
    @patch("pdf_utils.PyPDFLoader")
    @patch("pdf_utils.NamedTemporaryFile")
    def test_load_documents_reports_progress_and_source_metadata(
        self,
        mock_tempfile,
        mock_loader_cls,
        mock_remove,
    ):
        temp_context = MagicMock()
        temp_file = MagicMock()
        temp_file.name = "temp-progress.pdf"
        temp_context.__enter__.return_value = temp_file
        temp_context.__exit__.return_value = None
        mock_tempfile.return_value = temp_context

        loaded_docs = [
            SimpleNamespace(page_content="one", metadata={}),
            SimpleNamespace(page_content="two", metadata={}),
        ]
        loader = MagicMock()
        loader.load.return_value = loaded_docs
        mock_loader_cls.return_value = loader
        progress_callback = MagicMock()

        docs = load_documents(
            [FakeUpload("guide.pdf", b"pdf bytes")],
            progress_callback=progress_callback,
        )

        self.assertEqual(docs[0].metadata["source_page_count"], 2)
        self.assertEqual(docs[0].metadata["source_file_size"], len(b"pdf bytes"))
        self.assertEqual(progress_callback.call_count, 2)


if __name__ == "__main__":
    unittest.main()
