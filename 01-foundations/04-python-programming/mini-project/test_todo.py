"""Run: python -m unittest -v   (from the mini-project directory)"""
from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

import todo


class LogicTests(unittest.TestCase):
    def test_add_assigns_incrementing_ids_and_normalises_tags(self) -> None:
        tasks: list[todo.Task] = []
        a = todo.add_task(tasks, "  First ", tags=["Work", "work", " "])
        b = todo.add_task(tasks, "Second")
        self.assertEqual((a.id, b.id), (1, 2))
        self.assertEqual(a.title, "First")
        self.assertEqual(a.tags, ["work"])

    def test_ids_are_not_reused_after_removal_of_last(self) -> None:
        tasks: list[todo.Task] = []
        todo.add_task(tasks, "a"); todo.add_task(tasks, "b")
        tasks.pop(0)
        self.assertEqual(todo.add_task(tasks, "c").id, 3)

    def test_validation(self) -> None:
        with self.assertRaises(todo.TodoError):
            todo.add_task([], "   ")
        with self.assertRaises(todo.TodoError):
            todo.add_task([], "x", priority="urgent")
        with self.assertRaises(todo.TodoError):
            todo.add_task([], "x", due="31-01-2030")

    def test_done_and_undo(self) -> None:
        tasks: list[todo.Task] = []
        t = todo.add_task(tasks, "x")
        todo.set_done(tasks, t.id, True)
        self.assertTrue(t.done and t.completed)
        todo.set_done(tasks, t.id, False)
        self.assertFalse(t.done)
        self.assertIsNone(t.completed)

    def test_missing_task(self) -> None:
        with self.assertRaises(todo.TodoError):
            todo.find_task([], 5)

    def test_overdue(self) -> None:
        past = (date.today() - timedelta(days=1)).isoformat()
        future = (date.today() + timedelta(days=1)).isoformat()
        tasks: list[todo.Task] = []
        a = todo.add_task(tasks, "late", due=past)
        b = todo.add_task(tasks, "ok", due=future)
        self.assertTrue(a.is_overdue())
        self.assertFalse(b.is_overdue())
        todo.set_done(tasks, a.id, True)
        self.assertFalse(a.is_overdue())

    def test_filters(self) -> None:
        tasks: list[todo.Task] = []
        todo.add_task(tasks, "Write report", tags=["work"])
        todo.add_task(tasks, "Buy milk", tags=["home"])
        todo.set_done(tasks, 2, True)
        self.assertEqual([t.id for t in todo.filter_tasks(tasks, pending=True)], [1])
        self.assertEqual([t.id for t in todo.filter_tasks(tasks, done=True)], [2])
        self.assertEqual([t.id for t in todo.filter_tasks(tasks, tag="HOME")], [2])
        self.assertEqual([t.id for t in todo.filter_tasks(tasks, text="report")], [1])

    def test_sort_order(self) -> None:
        tasks: list[todo.Task] = []
        todo.add_task(tasks, "low", priority="low")
        todo.add_task(tasks, "high", priority="high")
        todo.add_task(tasks, "normal")
        self.assertEqual([t.title for t in todo.sort_tasks(tasks)], ["high", "normal", "low"])


class StoreAndCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "todo.json"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def cli(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = todo.main(["--file", str(self.path), *argv])
        return code, out.getvalue(), err.getvalue()

    def test_roundtrip_through_cli(self) -> None:
        self.assertEqual(self.cli("add", "Write tests", "-p", "high", "-t", "dev")[0], 0)
        code, out, _ = self.cli("list")
        self.assertEqual(code, 0)
        self.assertIn("Write tests", out)
        self.assertIn("#dev", out)
        self.assertEqual(self.cli("done", "1")[0], 0)
        _, out, _ = self.cli("stats")
        self.assertIn("done: 1", out)
        data = json.loads(self.path.read_text())
        self.assertTrue(data[0]["done"])

    def test_error_goes_to_stderr_with_exit_code_1(self) -> None:
        code, out, err = self.cli("done", "99")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("no task with id 99", err)

    def test_corrupt_file_is_reported(self) -> None:
        self.path.write_text("{not json")
        code, _, err = self.cli("list")
        self.assertEqual(code, 1)
        self.assertIn("corrupt", err)

    def test_edit_and_remove(self) -> None:
        self.cli("add", "old title")
        self.assertEqual(self.cli("edit", "1", "--title", "new title", "--due", "2030-01-31")[0], 0)
        _, out, _ = self.cli("list")
        self.assertIn("new title", out)
        self.assertIn("2030-01-31", out)
        self.assertEqual(self.cli("rm", "1")[0], 0)
        _, out, _ = self.cli("list")
        self.assertIn("(no tasks)", out)

    def test_export_csv(self) -> None:
        self.cli("add", "a, with comma", "-t", "x")
        target = Path(self.tmp.name) / "out.csv"
        self.assertEqual(self.cli("export", str(target))[0], 0)
        self.assertIn('"a, with comma"', target.read_text())

    def test_no_temp_files_left_behind(self) -> None:
        self.cli("add", "x")
        self.assertEqual([p.name for p in Path(self.tmp.name).iterdir()], ["todo.json"])


if __name__ == "__main__":
    unittest.main()
