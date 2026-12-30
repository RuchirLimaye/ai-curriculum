from __future__ import annotations

import unittest
from pathlib import Path

from k8s_lab import lint_manifest_text


class TestK8sLab(unittest.TestCase):
    def test_example_deployment_passes(self) -> None:
        text = (Path(__file__).resolve().parent.parent / "deployment.example.yaml").read_text(encoding="utf-8")
        self.assertEqual(lint_manifest_text(text), [])

    def test_missing_probes_and_non_root_are_flagged(self) -> None:
        bad = "image: my-api:latest\n"
        errs = lint_manifest_text(bad)
        self.assertTrue(any("runAsNonRoot" in e for e in errs))
        self.assertTrue(any(":latest" in e for e in errs))
        self.assertTrue(any("startupProbe" in e for e in errs))

    def test_gpu_without_toleration_is_flagged(self) -> None:
        gpu_bad = (
            "runAsNonRoot: true\nimage: api:v1\nstartupProbe:\nreadinessProbe:\nlivenessProbe:\n"
            "limits:\n  memory: 8Gi\n  nvidia.com/gpu: 1\n"
        )
        errs = lint_manifest_text(gpu_bad)
        self.assertTrue(any("tolerations" in e for e in errs))

    def test_valid_cpu_deployment_passes(self) -> None:
        cpu_ok = (
            "runAsNonRoot: true\nimage: api:sha-1\nstartupProbe:\nreadinessProbe:\nlivenessProbe:\n"
            "limits:\n  memory: 512Mi\n"
        )
        self.assertEqual(lint_manifest_text(cpu_ok), [])


if __name__ == "__main__":
    unittest.main()
