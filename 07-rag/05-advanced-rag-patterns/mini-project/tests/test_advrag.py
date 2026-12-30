from __future__ import annotations

import unittest

from advrag_lab import (
    TenantSemanticCache,
    corrective_retrieve,
    multi_query_rrf,
    parent_child_expand,
    route_query,
    run_ablation,
)


class TestAdvRagLab(unittest.TestCase):
    def test_parent_child_expands_and_deduplicates(self) -> None:
        res = parent_child_expand(
            ["c1", "c2", "c3"],
            {"c1": "p1", "c2": "p1", "c3": "p2"},
            {"p1": "Section 1", "p2": "Section 2"},
        )
        self.assertEqual(res, [("p1", "Section 1"), ("p2", "Section 2")])

    def test_multi_query_rrf_boosts_shared_doc(self) -> None:
        mapping = {"q1": ["d1", "d2"], "q2": ["d2", "d3"]}
        res = multi_query_rrf(["q1", "q2"], lambda q: mapping[q], top_k=2)
        self.assertEqual(res[0], "d2")

    def test_corrective_retrieve_rewrites_and_abstains_when_bounded(self) -> None:
        docs, rewrites = corrective_retrieve(
            "vague",
            lambda q: ["good"] if q == "specific" else ["noise"],
            lambda _q: "specific",
            lambda _q, d: "good" in d,
            max_rewrites=1,
        )
        self.assertEqual(docs, ["good"])
        self.assertEqual(rewrites, 1)

        empty, used = corrective_retrieve(
            "unanswerable",
            lambda _q: ["noise"],
            lambda q: q + "!",
            lambda _q, _d: False,
            max_rewrites=2,
        )
        self.assertEqual(empty, [])
        self.assertEqual(used, 2)

    def test_query_router(self) -> None:
        self.assertEqual(route_query("How many tickets were closed?"), "sql")
        self.assertEqual(route_query("What are the overall themes across all tickets?"), "graph")
        self.assertEqual(route_query("What is our SLA?"), "vector")

    def test_tenant_semantic_cache_isolates_tenants(self) -> None:
        cache = TenantSemanticCache()
        cache.put("tenant_a", "q4 revenue", "$10M")
        self.assertEqual(cache.get("tenant_a", "q4 revenue"), "$10M")
        self.assertIsNone(cache.get("tenant_b", "q4 revenue"))

    def test_ablation_reports_improvement(self) -> None:
        report = run_ablation(
            [("q1", "d1"), ("q2", "d2")],
            lambda q: ["d1"] if q == "q1" else [],
            lambda q: ["d1"] if q == "q1" else ["d2"],
        )
        self.assertEqual(report["baseline_recall"], 0.5)
        self.assertEqual(report["advanced_recall"], 1.0)
        self.assertEqual(report["delta"], 0.5)


if __name__ == "__main__":
    unittest.main()
