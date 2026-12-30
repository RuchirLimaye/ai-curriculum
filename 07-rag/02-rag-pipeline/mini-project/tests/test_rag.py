from __future__ import annotations

import unittest

from rag_baseline.pipeline import (
    Chunk,
    EvalItem,
    RAGIndex,
    answer_question,
    evaluate_rag,
    reciprocal_rank_fusion,
)


class TestRAGBaseline(unittest.TestCase):
    def _build_index(self) -> RAGIndex:
        idx = RAGIndex()
        idx.upsert_chunks(
            [
                Chunk("refund#0", "refund", "tenant_a", "Refunds are allowed within 14 days of purchase."),
                Chunk("err#0", "errors", "tenant_a", "Error E-402 means payment gateway timeout."),
                Chunk("sla#0", "sla", "tenant_a", "Enterprise SLA guarantees 99.9% uptime."),
                Chunk("secret#0", "secret", "tenant_b", "Tenant B secret roadmap: Project Apollo."),
            ]
        )
        return idx

    def test_hybrid_retrieval_and_citation_pass(self) -> None:
        idx = self._build_index()
        ans = answer_question(idx, "What does error E-402 mean?", tenant_id="tenant_a", top_k=2)
        self.assertIn("err#0", ans.citations)
        self.assertTrue(ans.valid_citations)

    def test_empty_retrieval_short_circuits_to_idk(self) -> None:
        idx = RAGIndex()
        ans = answer_question(idx, "Anything here?", tenant_id="tenant_a")
        self.assertEqual(ans.answer, "I don't know")
        self.assertEqual(ans.citations, ())
        self.assertTrue(ans.valid_citations)

    def test_tenant_acl_blocks_cross_tenant_retrieval(self) -> None:
        idx = self._build_index()
        ans = answer_question(idx, "Project Apollo secret roadmap", tenant_id="tenant_a", top_k=3)
        self.assertNotIn("secret#0", ans.retrieved_ids)

    def test_duplicate_chunks_are_deduplicated(self) -> None:
        idx = RAGIndex()
        count = idx.upsert_chunks(
            [
                Chunk("d1#0", "d1", "tenant_a", "Duplicate policy text."),
                Chunk("d2#0", "d2", "tenant_a", "Duplicate policy text."),
            ]
        )
        self.assertEqual(count, 1)

    def test_malformed_inputs_raise_value_error(self) -> None:
        idx = self._build_index()
        with self.assertRaises(ValueError):
            idx.upsert_chunks([Chunk("", "d1", "tenant_a", "text")])
        with self.assertRaises(ValueError):
            idx.retrieve("   ", tenant_id="tenant_a")
        with self.assertRaises(ValueError):
            idx.retrieve("query", tenant_id="", top_k=2)

    def test_rrf_combines_dense_and_sparse_ranks(self) -> None:
        fused = reciprocal_rank_fusion([["a", "b"], ["b", "c"]], k=60)
        self.assertEqual(fused[0][0], "b")

    def test_eval_set_reports_recall_and_citations(self) -> None:
        idx = self._build_index()
        eval_set = [
            EvalItem("refund window days", "tenant_a", "refund#0"),
            EvalItem("error E-402 payment", "tenant_a", "err#0"),
            EvalItem("enterprise uptime SLA", "tenant_a", "sla#0"),
        ]
        metrics = evaluate_rag(idx, eval_set, top_k=2)
        self.assertEqual(metrics.total, 3)
        self.assertEqual(metrics.recall_at_k, 1.0)
        self.assertEqual(metrics.citation_valid_rate, 1.0)


if __name__ == "__main__":
    unittest.main()
