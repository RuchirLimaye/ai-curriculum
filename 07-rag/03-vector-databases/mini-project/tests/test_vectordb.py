from __future__ import annotations

import unittest

from vectordb_lab import VectorCatalog, VectorCollection, VectorPoint


class TestVectorDBLab(unittest.TestCase):
    def test_binary_rescored_matches_exact_top_hits(self) -> None:
        col = VectorCollection("docs", dims=4)
        col.upsert(
            [
                VectorPoint("a", (0.9, 0.1, 0.0, 0.1), "t1"),
                VectorPoint("b", (0.8, 0.2, 0.1, 0.0), "t1"),
                VectorPoint("c", (-0.9, 0.0, 0.5, -0.3), "t1"),
            ]
        )
        q = (0.92, 0.1, 0.0, 0.1)
        exact = [pid for pid, _ in col.search_exact(q, tenant_id="t1", top_k=2)]
        approx = [pid for pid, _ in col.search_binary_rescored(q, tenant_id="t1", top_k=2, oversample=3)]
        self.assertEqual(exact, approx)

    def test_tenant_prefilter_isolates_tenants(self) -> None:
        col = VectorCollection("docs", dims=3)
        col.upsert(
            [
                VectorPoint("t1_doc", (0.5, 0.5, 0.0), "t1"),
                VectorPoint("t2_doc", (1.0, 0.0, 0.0), "t2"),
            ]
        )
        res = col.search_exact((1.0, 0.0, 0.0), tenant_id="t1", top_k=5)
        self.assertEqual([pid for pid, _ in res], ["t1_doc"])

    def test_dimension_mismatch_raises(self) -> None:
        col = VectorCollection("docs", dims=4)
        with self.assertRaises(ValueError):
            col.upsert([VectorPoint("bad", (1.0, 0.0), "t1")])
        with self.assertRaises(ValueError):
            col.search_exact((1.0, 0.0), tenant_id="t1")

    def test_blue_green_alias_swap(self) -> None:
        cat = VectorCatalog()
        c1 = cat.create_collection("v1", dims=2)
        c2 = cat.create_collection("v2", dims=4)
        c1.upsert([VectorPoint("d1", (1.0, 0.0), "t1")])
        c2.upsert([VectorPoint("d1", (1.0, 0.0, 0.0, 0.0), "t1")])
        cat.set_alias("live", "v1")
        self.assertEqual(cat.resolve("live").dims, 2)
        cat.set_alias("live", "v2")
        self.assertEqual(cat.resolve("live").dims, 4)


if __name__ == "__main__":
    unittest.main()
