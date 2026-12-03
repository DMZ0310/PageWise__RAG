import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import rag


class BuildConversationChainTests(unittest.TestCase):
    @patch("rag.build_retrieval_chain")
    @patch("rag.Chroma")
    @patch("rag.HuggingFaceEmbeddings")
    def test_uses_persisted_store_when_cache_exists(
        self,
        mock_embeddings,
        mock_chroma_cls,
        mock_build_chain,
    ):
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            document_set_id = "abc123"
            persist_dir = cache_root / document_set_id
            persist_dir.mkdir(parents=True)
            (persist_dir / "index.bin").write_text("ready", encoding="utf-8")

            mock_vector_store = MagicMock()
            mock_chroma_cls.return_value = mock_vector_store
            mock_build_chain.return_value = "cached-chain"

            with patch.object(rag, "VECTOR_STORE_ROOT", cache_root):
                chain, loaded_from_cache = rag.build_conversation_chain(
                    document_set_id,
                    config={"llm_model": "phi3", "embedding_model": "thenlper/gte-small"},
                )

        self.assertTrue(loaded_from_cache)
        self.assertEqual(chain, "cached-chain")
        mock_chroma_cls.assert_called_once()
        mock_build_chain.assert_called_once()
        self.assertEqual(mock_build_chain.call_args.args[0], mock_vector_store)
        self.assertEqual(mock_build_chain.call_args.args[1]["llm_model"], "phi3")

    @patch("rag.build_retrieval_chain")
    @patch("rag.Chroma.from_documents")
    @patch("rag.HuggingFaceEmbeddings")
    def test_builds_and_persists_store_when_cache_missing(
        self,
        mock_embeddings,
        mock_from_documents,
        mock_build_chain,
    ):
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            document_set_id = "def456"
            documents = [MagicMock()]
            chunks = [MagicMock(), MagicMock()]

            mock_vector_store = MagicMock()
            mock_from_documents.return_value = mock_vector_store
            mock_build_chain.return_value = "fresh-chain"

            with patch.object(rag, "VECTOR_STORE_ROOT", cache_root), \
                 patch("rag.split_documents", return_value=chunks) as mock_split_documents:
                chain, loaded_from_cache = rag.build_conversation_chain(
                    document_set_id,
                    documents,
                    {"chunk_size": 1200, "chunk_overlap": 200},
                )

        self.assertFalse(loaded_from_cache)
        self.assertEqual(chain, "fresh-chain")
        mock_split_documents.assert_called_once()
        mock_from_documents.assert_called_once()
        mock_vector_store.persist.assert_called_once()
        mock_build_chain.assert_called_once()
        self.assertEqual(mock_build_chain.call_args.args[0], mock_vector_store)
        self.assertEqual(mock_build_chain.call_args.args[1]["chunk_size"], 1200)

    def test_normalize_config_merges_defaults(self):
        config = rag.normalize_config({"llm_model": "phi3", "chunk_size": 1200})

        self.assertEqual(config["llm_model"], "phi3")
        self.assertEqual(config["chunk_size"], 1200)
        self.assertEqual(config["embedding_model"], rag.DEFAULT_CONFIG["embedding_model"])

    @patch("rag.get_cached_hf_snapshot_path", return_value=Path("C:/models/gte-small"))
    def test_resolve_local_embedding_model_prefers_cached_snapshot(self, mock_cached_path):
        resolved = rag.resolve_local_embedding_model("thenlper/gte-small")

        self.assertEqual(Path(resolved), Path("C:/models/gte-small"))

    def test_get_cached_hf_snapshot_path_returns_none_when_missing(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(rag, "HF_CACHE_ROOT", Path(temp_dir)):
                resolved = rag.get_cached_hf_snapshot_path("missing/model")

        self.assertIsNone(resolved)

    @patch("rag.HuggingFaceEmbeddings")
    def test_raises_when_documents_missing_and_cache_absent(self, mock_embeddings):
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(rag, "VECTOR_STORE_ROOT", Path(temp_dir)):
                with self.assertRaises(ValueError):
                    rag.build_conversation_chain("missing-docs")

        mock_embeddings.assert_not_called()


if __name__ == "__main__":
    unittest.main()
