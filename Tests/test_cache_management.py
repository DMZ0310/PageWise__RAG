import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import rag


class CacheMetadataTests(unittest.TestCase):
    def test_write_and_read_cache_metadata(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            documents = [
                SimpleNamespace(metadata={"source_name": "a.pdf", "section_title": "Intro", "source_page_count": 2, "source_file_size": 10}),
                SimpleNamespace(metadata={"source_name": "b.pdf", "section_title": "Summary", "source_page_count": 3, "source_file_size": 20}),
            ]

            with patch.object(rag, "VECTOR_STORE_ROOT", cache_root):
                metadata = rag.write_cache_metadata("set-1", documents, {"chunk_size": 1000})
                loaded = rag.read_cache_metadata("set-1")

        self.assertEqual(metadata["source_names"], ["a.pdf", "b.pdf"])
        self.assertEqual(metadata["chunk_count"], 2)
        self.assertEqual(metadata["section_count"], 2)
        self.assertEqual(metadata["total_pages"], 5)
        self.assertEqual(metadata["source_page_counts"]["a.pdf"], 2)
        self.assertEqual(metadata["config"]["chunk_size"], 1000)
        self.assertEqual(loaded["document_set_id"], "set-1")

    def test_touch_cache_metadata_updates_last_accessed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            documents = [SimpleNamespace(metadata={"source_name": "a.pdf"})]

            with patch.object(rag, "VECTOR_STORE_ROOT", cache_root):
                rag.write_cache_metadata("set-2", documents)
                metadata_path = rag.get_cache_metadata_path("set-2")
                before = json.loads(metadata_path.read_text(encoding="utf-8"))
                after = rag.touch_cache_metadata("set-2")

        self.assertEqual(before["created_at"], after["created_at"])
        self.assertGreaterEqual(after["last_accessed_at"], before["last_accessed_at"])


class CacheLifecycleTests(unittest.TestCase):
    def test_list_cache_entries_sorts_by_last_accessed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            newer = datetime.now(timezone.utc).isoformat()
            older = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()

            with patch.object(rag, "VECTOR_STORE_ROOT", cache_root):
                for cache_id, timestamp in [("old", older), ("new", newer)]:
                    cache_dir = cache_root / cache_id
                    cache_dir.mkdir(parents=True)
                    (cache_dir / rag.CACHE_METADATA_FILE).write_text(
                        json.dumps(
                            {
                                "document_set_id": cache_id,
                                "source_names": [f"{cache_id}.pdf"],
                                "last_accessed_at": timestamp,
                            }
                        ),
                        encoding="utf-8",
                    )

                entries = rag.list_cache_entries()

        self.assertEqual(entries[0]["document_set_id"], "new")
        self.assertEqual(entries[1]["document_set_id"], "old")

    def test_clear_cache_removes_target_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            target = cache_root / "set-3"
            target.mkdir(parents=True)
            (target / "dummy.txt").write_text("x", encoding="utf-8")

            with patch.object(rag, "VECTOR_STORE_ROOT", cache_root):
                removed = rag.clear_cache("set-3")

        self.assertEqual(removed, 1)
        self.assertFalse(target.exists())

    def test_remove_cache_directory_retries_permission_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "set-locked"
            target.mkdir(parents=True)
            calls = {"count": 0}

            def flaky_rmtree(path):
                calls["count"] += 1
                if calls["count"] == 1:
                    raise PermissionError("locked")
                Path(path).rmdir()

            with patch("rag.shutil.rmtree", side_effect=flaky_rmtree), \
                 patch("rag.time.sleep"), \
                 patch("rag.gc.collect"):
                rag.remove_cache_directory(target)

        self.assertEqual(calls["count"], 2)
        self.assertFalse(target.exists())

    def test_cleanup_stale_caches_removes_old_entries(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            stale_time = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
            fresh_time = datetime.now(timezone.utc).isoformat()

            with patch.object(rag, "VECTOR_STORE_ROOT", cache_root):
                for cache_id, timestamp in [("stale", stale_time), ("fresh", fresh_time)]:
                    cache_dir = cache_root / cache_id
                    cache_dir.mkdir(parents=True)
                    (cache_dir / rag.CACHE_METADATA_FILE).write_text(
                        json.dumps(
                            {
                                "document_set_id": cache_id,
                                "last_accessed_at": timestamp,
                            }
                        ),
                        encoding="utf-8",
                    )

                removed = rag.cleanup_stale_caches(max_age_days=14)
                stale_exists = (cache_root / "stale").exists()
                fresh_exists = (cache_root / "fresh").exists()

        self.assertEqual(removed, 1)
        self.assertFalse(stale_exists)
        self.assertTrue(fresh_exists)


if __name__ == "__main__":
    unittest.main()
