"""Unit tests for personal.core SQLite persistence, runner, and journal helpers."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from personal.core import (
    clear_runs,
    get_progress,
    get_runs,
    init_db,
    read_journal,
    record_run,
    reset_personal_data,
    run_python_code,
    save_progress,
    write_journal,
)


class TestPersonalCore(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tmpdir.name)
        self.db_path = self.root / "personal.db"
        init_db(self.db_path)

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_run_python_code_success_and_error(self) -> None:
        ok = run_python_code("print('hello studio')", timeout=5)
        self.assertEqual(ok["exit_code"], 0)
        self.assertFalse(ok["timed_out"])
        self.assertEqual(ok["stdout"].strip(), "hello studio")

        err = run_python_code("raise ValueError('boom')", timeout=5)
        self.assertNotEqual(err["exit_code"], 0)
        self.assertIn("ValueError: boom", err["stderr"])

    def test_run_python_code_timeout(self) -> None:
        res = run_python_code("import time; time.sleep(5)", timeout=1)
        self.assertTrue(res["timed_out"])
        self.assertEqual(res["exit_code"], 124)
        self.assertIn("timed out", res["stderr"].lower())

    def test_runs_persistence_filter_and_clear(self) -> None:
        record_run(self.db_path, "01-intro", "print(1)", "1\n", "", 0)
        record_run(self.db_path, "02-math", "print(2)", "2\n", "", 0)
        record_run(self.db_path, "01-intro", "print(3)", "3\n", "", 0)

        all_runs = get_runs(self.db_path)
        self.assertEqual(len(all_runs), 3)
        self.assertEqual(all_runs[0]["code"], "print(3)")

        intro_runs = get_runs(self.db_path, lesson_id="01-intro")
        self.assertEqual(len(intro_runs), 2)

        deleted = clear_runs(self.db_path, lesson_id="01-intro")
        self.assertEqual(deleted, 2)
        self.assertEqual(len(get_runs(self.db_path)), 1)

        clear_runs(self.db_path)
        self.assertEqual(get_runs(self.db_path), [])

    def test_progress_sm2_and_reset(self) -> None:
        state = save_progress(
            self.db_path,
            lesson_id="01-foundations/01-python",
            completed=True,
            sm2_cards=[
                {"card_idx": 0, "interval": 6.0, "ease": 2.6, "next_due": "2027-01-05"},
                {"card_idx": 1, "interval": 1.0, "ease": 2.5, "next_due": "2026-12-31"},
            ],
        )
        self.assertEqual(state["completed_lessons"], ["01-foundations/01-python"])
        self.assertEqual(len(state["sm2_cards"]), 2)
        self.assertEqual(state["sm2_cards"][0]["interval"], 6.0)

        # Verify per-lesson SM-2 isolation
        state2 = save_progress(
            self.db_path,
            lesson_id="02-math/01-linalg",
            completed=True,
            sm2_cards=[
                {"lesson_id": "02-math/01-linalg", "card_idx": 0, "interval": 12.0, "ease": 2.7, "next_due": "2027-01-12"},
            ],
        )
        self.assertEqual(len(state2["sm2_cards"]), 3)

        record_run(self.db_path, "01-foundations/01-python", "print(1)", "1\n", "", 0)
        reset_personal_data(self.db_path)

        after_reset = get_progress(self.db_path)
        self.assertEqual(after_reset["completed_lessons"], [])
        self.assertEqual(after_reset["sm2_cards"], [])
        self.assertEqual(get_runs(self.db_path), [])

    def test_journal_read_write_and_path_safety(self) -> None:
        written = write_journal(self.root, "- **Learned:** Backprop\n", week="2026-52")
        self.assertTrue(written["exists"])
        self.assertEqual(written["path"], "13-learning-management/journal/2026-52.md")

        loaded = read_journal(self.root, week="2026-52")
        self.assertTrue(loaded["exists"])
        self.assertIn("Backprop", loaded["content"])
        self.assertEqual(loaded["weeks"], ["2026-52"])

        with self.assertRaises(ValueError):
            read_journal(self.root, week="../../etc/passwd")
        with self.assertRaises(ValueError):
            write_journal(self.root, "bad", week="../evil")


if __name__ == "__main__":
    unittest.main()
