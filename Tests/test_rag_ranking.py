import unittest
from types import SimpleNamespace

from langchain_core.documents import Document

from rag import (
    assess_evidence,
    build_prompt,
    is_heading,
    normalize_terms,
    rerank_documents,
    split_document_by_sections,
)


class HeadingTests(unittest.TestCase):
    def test_detects_numbered_heading(self):
        self.assertTrue(is_heading("2.1 Executive Summary"))

    def test_detects_uppercase_heading(self):
        self.assertTrue(is_heading("RISK FACTORS"))

    def test_rejects_regular_sentence(self):
        self.assertFalse(is_heading("This is a normal sentence in a paragraph."))


class SectionSplitTests(unittest.TestCase):
    def test_splits_document_by_detected_headings(self):
        doc = Document(
            page_content="INTRODUCTION\nFirst section text.\n\nDETAILS\nSecond section text.",
            metadata={"page": 0, "source_name": "demo.pdf"},
        )

        sections = split_document_by_sections(doc)

        self.assertEqual(len(sections), 2)
        self.assertEqual(sections[0].metadata["section_title"], "INTRODUCTION")
        self.assertIn("First section text.", sections[0].page_content)
        self.assertEqual(sections[1].metadata["section_title"], "DETAILS")


class RankingTests(unittest.TestCase):
    def test_normalize_terms_filters_short_tokens(self):
        terms = normalize_terms("The plan has four major steps in 2026.")

        self.assertIn("plan", terms)
        self.assertIn("2026", terms)
        self.assertNotIn("the", terms)

    def test_reranking_prefers_better_overlap(self):
        candidates = [
            (
                Document(
                    page_content="Revenue growth and operating margin improved materially.",
                    metadata={"source_name": "a.pdf", "page": 0},
                ),
                0.72,
            ),
            (
                Document(
                    page_content="General corporate overview without the requested metrics.",
                    metadata={"source_name": "b.pdf", "page": 0},
                ),
                0.74,
            ),
        ]

        ranked = rerank_documents("What happened to revenue growth margin?", candidates)

        self.assertGreaterEqual(ranked[0].score, ranked[1].score)
        self.assertIn("rerank_score", ranked[0].document.metadata)
        self.assertIn("keyword_overlap", ranked[0].document.metadata)

    def test_build_prompt_includes_history_and_context(self):
        ranked_docs = [
            Document(
                page_content="Key revenue details.",
                metadata={
                    "source_name": "report.pdf",
                    "page": 1,
                    "section_title": "Revenue",
                },
            )
        ]

        prompt = build_prompt(
            "How did revenue change?",
            [("Summarize the report", "It discusses revenue.")],
            ranked_docs,
        )

        self.assertIn("Conversation history:", prompt)
        self.assertIn("File: report.pdf", prompt)
        self.assertIn("Section: Revenue", prompt)
        self.assertIn("Question: How did revenue change?", prompt)

    def test_assess_evidence_marks_weak_support_when_scores_are_low(self):
        docs = [
            Document(
                page_content="Thin context.",
                metadata={"source_name": "report.pdf", "rerank_score": 0.18},
            )
        ]

        summary = assess_evidence(docs)

        self.assertEqual(summary["support_level"], "weak")
        self.assertLess(summary["top_score"], 0.32)

    def test_assess_evidence_marks_strong_support_for_multiple_good_sources(self):
        docs = [
            Document(
                page_content="Revenue improved.",
                metadata={"source_name": "a.pdf", "rerank_score": 0.71},
            ),
            Document(
                page_content="Margin also improved.",
                metadata={"source_name": "b.pdf", "rerank_score": 0.62},
            ),
        ]

        summary = assess_evidence(docs)

        self.assertEqual(summary["support_level"], "strong")
        self.assertEqual(summary["distinct_files"], 2)

    def test_build_prompt_includes_evidence_assessment(self):
        ranked_docs = [
            Document(
                page_content="Key revenue details.",
                metadata={
                    "source_name": "report.pdf",
                    "page": 1,
                    "section_title": "Revenue",
                    "rerank_score": 0.61,
                },
            )
        ]

        summary = assess_evidence(ranked_docs)
        prompt = build_prompt("How did revenue change?", [], ranked_docs, summary)

        self.assertIn("Evidence assessment:", prompt)
        self.assertIn(summary["support_level"], prompt)


if __name__ == "__main__":
    unittest.main()
