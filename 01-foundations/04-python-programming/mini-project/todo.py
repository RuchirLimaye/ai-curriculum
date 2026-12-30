"""todo: a small command-line task manager (argparse + JSON storage).

Usage examples:
    python todo.py add "Write report" --priority high --due 2030-01-31 --tag work --tag writing
    python todo.py list
    python todo.py list --pending --tag work
    python todo.py done 1
    python todo.py stats
Storage file: --file PATH, or $TODO_FILE, or ~/.todo.json
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Iterable

PRIORITIES = ("low", "normal", "high")
PRIORITY_MARK = {"low": "-", "normal": " ", "high": "!"}


class TodoError(Exception):
    """A user-facing error (bad input, missing task, corrupt file)."""


@dataclass
class Task:
    id: int
    title: str
    done: bool = False
    priority: str = "normal"
    due: str | None = None  # ISO date, e.g. 2030-01-31
    tags: list[str] = field(default_factory=list)
    created: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    completed: str | None = None

    def is_overdue(self, today: date | None = None) -> bool:
        if self.done or not self.due:
            return False
        return date.fromisoformat(self.due) < (today or date.today())


# ---------- storage ----------
class Store:
    def __init__(self, path: Path) -> None:
        self.path = Path(path)

    def load(self) -> list[Task]:
        if not self.path.exists():
            return []
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            return [Task(**item) for item in raw]
        except (json.JSONDecodeError, TypeError) as exc:
            raise TodoError(f"{self.path} is corrupt: {exc}") from exc

    def save(self, tasks: Iterable[Task]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps([asdict(t) for t in tasks], indent=2, ensure_ascii=False)
        # Write to a temp file then replace: a crash cannot leave a half-written file.
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(payload)
            os.replace(tmp, self.path)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise


# ---------- logic (pure functions: easy to test) ----------
def parse_due(value: str | None) -> str | None:
    if value is None:
        return None
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise TodoError(f"invalid date {value!r}; use YYYY-MM-DD") from None


def add_task(tasks: list[Task], title: str, priority: str = "normal", due: str | None = None,
             tags: list[str] | None = None) -> Task:
    title = title.strip()
    if not title:
        raise TodoError("title must not be empty")
    if priority not in PRIORITIES:
        raise TodoError(f"priority must be one of {', '.join(PRIORITIES)}")
    task = Task(
        id=max((t.id for t in tasks), default=0) + 1,
        title=title,
        priority=priority,
        due=parse_due(due),
        tags=sorted({t.strip().lower() for t in (tags or []) if t.strip()}),
    )
    tasks.append(task)
    return task


def find_task(tasks: list[Task], task_id: int) -> Task:
    for t in tasks:
        if t.id == task_id:
            return t
    raise TodoError(f"no task with id {task_id}")


def set_done(tasks: list[Task], task_id: int, done: bool) -> Task:
    t = find_task(tasks, task_id)
    t.done = done
    t.completed = datetime.now().isoformat(timespec="seconds") if done else None
    return t


def filter_tasks(tasks: list[Task], *, pending: bool = False, done: bool = False, tag: str | None = None,
                 overdue: bool = False, text: str | None = None) -> list[Task]:
    result = tasks
    if pending:
        result = [t for t in result if not t.done]
    if done:
        result = [t for t in result if t.done]
    if tag:
        result = [t for t in result if tag.lower() in t.tags]
    if overdue:
        result = [t for t in result if t.is_overdue()]
    if text:
        needle = text.lower()
        result = [t for t in result if needle in t.title.lower()]
    return result


def sort_tasks(tasks: list[Task]) -> list[Task]:
    rank = {"high": 0, "normal": 1, "low": 2}
    # pending first, then priority, then due date (no date last), then id
    return sorted(tasks, key=lambda t: (t.done, rank[t.priority], t.due or "9999-12-31", t.id))


def stats(tasks: list[Task]) -> dict[str, int]:
    return {
        "total": len(tasks),
        "done": sum(t.done for t in tasks),
        "pending": sum(not t.done for t in tasks),
        "overdue": sum(t.is_overdue() for t in tasks),
    }


def format_task(t: Task) -> str:
    box = "x" if t.done else " "
    due = t.due or "----------"
    flag = " OVERDUE" if t.is_overdue() else ""
    tags = " " + " ".join(f"#{x}" for x in t.tags) if t.tags else ""
    return f"{t.id:>3} [{box}] {PRIORITY_MARK[t.priority]} {due}  {t.title}{tags}{flag}"


# ---------- CLI ----------
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="todo", description="Tiny todo manager")
    p.add_argument("--file", default=os.environ.get("TODO_FILE", str(Path.home() / ".todo.json")))
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add", help="add a task")
    a.add_argument("title")
    a.add_argument("--priority", "-p", choices=PRIORITIES, default="normal")
    a.add_argument("--due", help="YYYY-MM-DD")
    a.add_argument("--tag", "-t", action="append", default=[], help="repeatable")

    ls = sub.add_parser("list", help="list tasks")
    ls.add_argument("--pending", action="store_true")
    ls.add_argument("--done", action="store_true")
    ls.add_argument("--overdue", action="store_true")
    ls.add_argument("--tag")
    ls.add_argument("--search")

    for name in ("done", "undo", "rm"):
        s = sub.add_parser(name, help=f"{name} a task")
        s.add_argument("id", type=int)

    e = sub.add_parser("edit", help="edit a task")
    e.add_argument("id", type=int)
    e.add_argument("--title")
    e.add_argument("--priority", choices=PRIORITIES)
    e.add_argument("--due", help="YYYY-MM-DD or 'none' to clear")

    sub.add_parser("stats", help="show counts")
    ex = sub.add_parser("export", help="export to CSV")
    ex.add_argument("path")
    return p


def run(args: argparse.Namespace, store: Store) -> int:
    tasks = store.load()

    if args.cmd == "add":
        t = add_task(tasks, args.title, args.priority, args.due, args.tag)
        store.save(tasks)
        print(f"added #{t.id}: {t.title}")
    elif args.cmd == "list":
        shown = filter_tasks(tasks, pending=args.pending, done=args.done, tag=args.tag,
                             overdue=args.overdue, text=args.search)
        if not shown:
            print("(no tasks)")
        for t in sort_tasks(shown):
            print(format_task(t))
    elif args.cmd in ("done", "undo"):
        t = set_done(tasks, args.id, args.cmd == "done")
        store.save(tasks)
        print(f"{'completed' if t.done else 'reopened'} #{t.id}: {t.title}")
    elif args.cmd == "rm":
        t = find_task(tasks, args.id)
        tasks.remove(t)
        store.save(tasks)
        print(f"removed #{t.id}: {t.title}")
    elif args.cmd == "edit":
        t = find_task(tasks, args.id)
        if args.title is not None:
            if not args.title.strip():
                raise TodoError("title must not be empty")
            t.title = args.title.strip()
        if args.priority:
            t.priority = args.priority
        if args.due is not None:
            t.due = None if args.due.lower() == "none" else parse_due(args.due)
        store.save(tasks)
        print(f"updated #{t.id}")
    elif args.cmd == "stats":
        for key, value in stats(tasks).items():
            print(f"{key:>8}: {value}")
    elif args.cmd == "export":
        with open(args.path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "title", "done", "priority", "due", "tags"])
            for t in tasks:
                w.writerow([t.id, t.title, t.done, t.priority, t.due or "", ";".join(t.tags)])
        print(f"exported {len(tasks)} tasks to {args.path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return run(args, Store(Path(args.file)))
    except TodoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
