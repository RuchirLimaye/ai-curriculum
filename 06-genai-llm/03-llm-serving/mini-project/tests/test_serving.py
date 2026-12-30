from __future__ import annotations

import unittest

from serving_lab import (
    OverloadedError,
    RequestCancelledError,
    ServingGateway,
    estimate_vram_gb,
)


class TestServingLab(unittest.TestCase):
    def test_vram_sizing_fp16_vs_int4(self) -> None:
        fp16 = estimate_vram_gb(14.0, 2.0, active_seqs=4)
        int4 = estimate_vram_gb(14.0, 0.5, active_seqs=4)
        self.assertGreater(fp16, 24.0)
        self.assertLess(int4, 16.0)

    def test_cascade_routes_small_then_escalates(self) -> None:
        gw = ServingGateway()
        r1 = gw.handle_request("hi", complexity=0.1, small_confidence=0.95)
        r2 = gw.handle_request("complex proof", complexity=0.85)
        self.assertEqual(r1.backend, "vllm-small")
        self.assertFalse(r1.escalated)
        self.assertEqual(r2.backend, "vllm-large")
        self.assertTrue(r2.escalated)

    def test_fallback_when_self_hosted_unhealthy(self) -> None:
        gw = ServingGateway(small_healthy=False, large_healthy=False)
        res = gw.handle_request("hello", complexity=0.1)
        self.assertEqual(res.backend, "hosted-fallback")

    def test_admission_control_rejects_when_full(self) -> None:
        gw = ServingGateway(max_pending=2, active_requests=2)
        with self.assertRaises(OverloadedError):
            gw.handle_request("hello")

    def test_cancellation_aborts_and_releases_slot(self) -> None:
        gw = ServingGateway(max_pending=1)
        with self.assertRaises(RequestCancelledError):
            gw.handle_request("hello", cancelled=True)
        self.assertEqual(gw.active_requests, 0)

    def test_e2e_latency_formula(self) -> None:
        gw = ServingGateway()
        res = gw.handle_request("one two three four", max_tokens=10, complexity=0.1)
        expected = res.ttft_ms + (res.output_tokens - 1) * res.tpot_ms
        self.assertAlmostEqual(res.e2e_ms, expected)


if __name__ == "__main__":
    unittest.main()
