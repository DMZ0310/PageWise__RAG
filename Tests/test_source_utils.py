import unittest
from types import SimpleNamespace

from source_utils import build_source_entries, format_support_label, highlight_text


class HighlightTextTests(unittest.TestCase):
    def test_wraps_long_keywords_in_mark_tags(self):
        result = highlight_text(
            "Alpha beta gamma delta",
            "Alpha gamma tiny",
        )

        self.assertIn("<mark>Alpha</mark>", result)
        self.assertIn("<mark>gamma</mark>", result)
        self.assertNotIn("<mark>tiny</mark>", result)

    def test_ignores_words_shorter_than_four_characters(self):
        result = highlight_text("This is only a test", "is a an")

        self.assertEqual(result, "This is only a test")

    def test_escapes_html_before_highlighting(self):
        result = highlight_text("<script>alert(1)</script> Revenue", "Revenue")

        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", result)
        self.assertIn("<mark>Revenue</mark>", result)


class BuildSourceEntriesTests(unittest.TestCase):
    def test_builds_entries_with_defaults(self):
        documents = [
            SimpleNamespace(
                page_content="A" * 800,
                metadata={"source_name": "guide.pdf", "page": 2},
            )
        ]

        entries = build_source_entries(documents)

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["file_name"], "guide.pdf")
        self.assertEqual(entries[0]["source_id"], "guide.pdf:2:0")
        self.assertEqual(entries[0]["page_index"], 2)
        self.assertEqual(entries[0]["page_number"], 3)
        self.assertEqual(entries[0]["section_title"], "Page Content")
        self.assertEqual(entries[0]["snippet"], "A" * 280)
        self.assertEqual(len(entries[0]["preview"]), 700)

    def test_deduplicates_repeated_source_chunks(self):
        repeated = "Repeated source text " * 20
        documents = [
            SimpleNamespace(
                page_content=repeated,
                metadata={"source_name": "guide.pdf", "page": 0},
            ),
            SimpleNamespace(
                page_content=repeated,
                metadata={"source_name": "guide.pdf", "page": 0},
            ),
        ]

        entries = build_source_entries(documents)

        self.assertEqual(len(entries), 1)

    def test_limits_results_to_top_four_documents(self):
        documents = [
            SimpleNamespace(
                page_content=f"Content {index}",
                metadata={"source_name": f"doc-{index}.pdf", "page": index},
            )
            for index in range(5)
        ]

        entries = build_source_entries(documents)

        self.assertEqual(len(entries), 4)
        self.assertEqual(entries[-1]["file_name"], "doc-3.pdf")

    def test_includes_scores_and_section_metadata(self):
        documents = [
            SimpleNamespace(
                page_content="Scoped content",
                metadata={
                    "source_name": "guide.pdf",
                    "page": 1,
                    "section_title": "Introduction",
                    "vector_score": 0.81,
                    "keyword_overlap": 0.5,
                    "rerank_score": 0.74,
                },
            )
        ]

        entries = build_source_entries(documents)

        self.assertEqual(entries[0]["section_title"], "Introduction")
        self.assertEqual(entries[0]["vector_score"], 0.81)
        self.assertEqual(entries[0]["keyword_overlap"], 0.5)
        self.assertEqual(entries[0]["rerank_score"], 0.74)


class SupportLabelTests(unittest.TestCase):
    def test_formats_support_label_with_score(self):
        label = format_support_label({"support_level": "moderate", "top_score": 0.53})

        self.assertEqual(label, "Moderate support (0.53)")

    def test_formats_support_label_without_score(self):
        label = format_support_label({"support_level": "weak"})

        self.assertEqual(label, "Weak support")


if __name__ == "__main__":
    unittest.main()
