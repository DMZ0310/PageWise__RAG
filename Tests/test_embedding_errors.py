import unittest
from unittest.mock import patch

import rag


class EmbeddingErrorTests(unittest.TestCase):
    @patch("rag.HuggingFaceEmbeddings", side_effect=RuntimeError("network blocked"))
    def test_get_embeddings_wraps_setup_failures(self, mock_embeddings):
        rag.get_embeddings.cache_clear()

        with self.assertRaises(rag.EmbeddingSetupError) as ctx:
            rag.get_embeddings("thenlper/gte-small")

        self.assertIn("embedding model could not be loaded", str(ctx.exception).lower())
        mock_embeddings.assert_called_once()


if __name__ == "__main__":
    unittest.main()
