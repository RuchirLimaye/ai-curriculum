"""Run all module test suites and print a concise pass/fail summary."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent


def find_test_dirs() -> list[Path]:
    return sorted(
        p for p in ROOT.rglob("tests")
        if p.is_dir()
        and "_sources" not in p.parts
        and ".venv" not in p.parts
        and any(p.glob("test_*.py"))
    )


def main() -> int:
    test_dirs = find_test_dirs()
    passed, failed = 0, 0
    for td in test_dirs:
        rel = td.parent.relative_to(ROOT)
        proc = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"],
            cwd=td.parent,
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0:
            passed += 1
        else:
            failed += 1
            print(f"FAIL: {rel}")
    print(f"\nSummary: {passed} passed, {failed} failed (total {len(test_dirs)} suites)")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
