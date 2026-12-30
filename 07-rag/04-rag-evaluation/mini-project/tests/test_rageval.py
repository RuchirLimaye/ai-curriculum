from __future__ import annotations

import unittest

from rageval_lab import (
    EvalRecord,
    SuiteReport,
    citation_precision,
    ci_regression_gate,
    evaluate_suite,
    ndcg_at_k,
    recall_at_k,
    reciprocal_rank,
)


class TestRagEvalLab(unittest.TestCase):
    def test_retrieval_metrics(self) -> None:
        self.assertEqual(recall_at_k(("a", "b", "c"), frozenset({"b"}), k=2), 1.0)
        self.assertEqual(reciprocal_rank(("a", "b", "c"), frozenset({"b"})), 0.5)
        self.assertGreater(ndcg_at_k(("b", "a"), frozenset({"b"}), k=2), ndcg_at_k(("a", "b"), frozenset({"b"}), k=2))

    def test_citation_precision_catches_hallucinated_ids(self) -> None:
        self.assertEqual(citation_precision(("c1", "c99"), ("c1", "c2")), 0.5)
        self.assertEqual(citation_precision((), ("c1",)), 0.0)

    def test_evaluate_suite_combines_answerable_and_refusals(self) -> None:
        records = [
            EvalRecord("q1", True, frozenset({"c1"}), ("c1", "c2"), ("c1",), False),
            EvalRecord("q2", False, frozenset(), (), (), True),
            EvalRecord("q3", False, frozenset(), (), ("c1",), False),  # hallucinated instead of abstaining
        ]
        rep = evaluate_suite(records, k=2)
        self.assertEqual(rep.recall_at_k, 1.0)
        self.assertEqual(rep.refusal_accuracy, 0.5)

    def test_ci_gate_blocks_regression(self) -> None:
        base = SuiteReport(0.90, 0.75, 0.80, 1.0, 0.95)
        worse = SuiteReport(0.82, 0.75, 0.80, 1.0, 0.95)
        ok, failures = ci_regression_gate(base, worse, max_drop=0.02)
        self.assertFalse(ok)
        self.assertEqual(len(failures), 1)


if __name__ == "__main__":
    unittest.main()
