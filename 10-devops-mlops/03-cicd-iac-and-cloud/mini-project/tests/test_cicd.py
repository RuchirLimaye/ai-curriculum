from __future__ import annotations

import unittest
from pathlib import Path

from cicd_lab import check_iac_policy, validate_workflow_text


class TestCICDLab(unittest.TestCase):
    def test_example_workflow_passes(self) -> None:
        wf = (Path(__file__).resolve().parent.parent / "ci.example.yml").read_text(encoding="utf-8")
        self.assertEqual(validate_workflow_text(wf), [])

    def test_workflow_rejects_static_key_latest_and_missing_trivy(self) -> None:
        bad = "env:\n  AWS_SECRET_ACCESS_KEY: foo\nrun: docker build -t app:latest . && pytest"
        errs = validate_workflow_text(bad)
        self.assertTrue(any("AWS_SECRET_ACCESS_KEY" in e for e in errs))
        self.assertTrue(any(":latest" in e for e in errs))
        self.assertTrue(any("trivy" in e for e in errs))

    def test_iac_policy_flags_public_bucket_and_open_db(self) -> None:
        violations = check_iac_policy(
            [
                {"type": "bucket", "name": "b1", "encrypted": False, "public_access": True},
                {"type": "security_group", "name": "sg1", "ingress": [{"cidr": "0.0.0.0/0", "port": 6379}]},
            ]
        )
        self.assertEqual(len(violations), 3)

    def test_iac_policy_allows_private_encrypted_resources(self) -> None:
        violations = check_iac_policy(
            [
                {"type": "bucket", "name": "b1", "encrypted": True, "public_access": False},
                {"type": "security_group", "name": "sg1", "ingress": [{"cidr": "10.0.0.0/8", "port": 5432}]},
            ]
        )
        self.assertEqual(violations, [])


if __name__ == "__main__":
    unittest.main()
