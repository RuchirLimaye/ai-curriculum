"""Core SQLite persistence, subprocess code runner, and journal helpers."""

from __future__ import annotations

import os
import re
import sqlite3
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

JOURNAL_WEEK_RE = re.compile(r"^\d{4}-(?:W)?\d{2}$")
JOURNAL_REL_DIR = Path("13-learning-management") / "journal"


def default_data_dir() -> Path:
    """Return the default directory for SQLite persistence."""
    env_dir = os.environ.get("PERSONAL_DATA_DIR")
    if env_dir:
        return Path(env_dir)
    container_data = Path("/app/data")
    if container_data.exists():
        return container_data
    return Path(__file__).resolve().parent / "data"


def default_db_path() -> Path:
    """Return the default SQLite database file path."""
    env_db = os.environ.get("PERSONAL_DB_PATH")
    if env_db:
        return Path(env_db)
    return default_data_dir() / "personal.db"


def default_workspace_dir() -> Path:
    """Return the default workspace root directory."""
    env_ws = os.environ.get("PERSONAL_WORKSPACE_DIR")
    if env_ws:
        return Path(env_ws)
    container_ws = Path("/app/workspace")
    if container_ws.exists():
        return container_ws
    return Path(__file__).resolve().parent.parent


def _connect(db_path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str | Path) -> None:
    """Initialize SQLite tables for runs, lesson progress, and SM-2 cards."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with _connect(path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lesson_id TEXT NOT NULL,
                code TEXT NOT NULL,
                stdout TEXT NOT NULL,
                stderr TEXT NOT NULL,
                exit_code INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_runs_lesson_id ON runs (lesson_id);

            CREATE TABLE IF NOT EXISTS progress (
                lesson_id TEXT PRIMARY KEY,
                completed INTEGER NOT NULL DEFAULT 1,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sm2_cards (
                lesson_id TEXT NOT NULL DEFAULT '',
                card_idx INTEGER NOT NULL,
                interval REAL NOT NULL,
                ease REAL NOT NULL,
                next_due TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (lesson_id, card_idx)
            );
            """
        )
        # Migrate legacy sm2_cards table lacking lesson_id column if present
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(sm2_cards)").fetchall()]
        if "lesson_id" not in cols:
            conn.executescript(
                """
                ALTER TABLE sm2_cards RENAME TO sm2_cards_old;
                CREATE TABLE sm2_cards (
                    lesson_id TEXT NOT NULL DEFAULT '',
                    card_idx INTEGER NOT NULL,
                    interval REAL NOT NULL,
                    ease REAL NOT NULL,
                    next_due TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (lesson_id, card_idx)
                );
                INSERT INTO sm2_cards (lesson_id, card_idx, interval, ease, next_due, updated_at)
                SELECT '', card_idx, interval, ease, next_due, updated_at FROM sm2_cards_old;
                DROP TABLE sm2_cards_old;
                """
            )


def run_python_code(code: str, timeout: int = 10) -> dict[str, Any]:
    """Execute Python code in an isolated subprocess with a strict timeout and optional matplotlib capture."""
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    env.setdefault("MPLBACKEND", "Agg")
    wrapper = (
        "import sys, json, base64, io\n"
        "_user_code = sys.stdin.read()\n"
        "_ns = {'__name__': '__main__'}\n"
        "try:\n"
        "    exec(compile(_user_code, '<sandbox>', 'exec'), _ns)\n"
        "finally:\n"
        "    _imgs = []\n"
        "    if 'matplotlib.pyplot' in sys.modules:\n"
        "        import matplotlib.pyplot as _plt\n"
        "        for _num in _plt.get_fignums():\n"
        "            _buf = io.BytesIO()\n"
        "            _plt.figure(_num).savefig(_buf, format='png', bbox_inches='tight', dpi=120)\n"
        "            _imgs.append(base64.b64encode(_buf.getvalue()).decode('ascii'))\n"
        "        _plt.close('all')\n"
        "    if _imgs:\n"
        "        print('\\n__AIQUEST_IMAGES__:' + json.dumps(_imgs))\n"
    )
    try:
        proc = subprocess.run(
            [sys.executable, "-c", wrapper],
            input=code,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
        stdout = proc.stdout
        images: list[str] = []
        marker = "\n__AIQUEST_IMAGES__:"
        if marker in stdout:
            stdout, img_json = stdout.rsplit(marker, 1)
            try:
                import json as _json
                images = _json.loads(img_json.strip())
            except Exception:
                images = []
        elif stdout.startswith("__AIQUEST_IMAGES__:"):
            try:
                import json as _json
                images = _json.loads(stdout[len("__AIQUEST_IMAGES__:"):].strip())
                stdout = ""
            except Exception:
                images = []
        return {
            "stdout": stdout,
            "stderr": proc.stderr,
            "exit_code": proc.returncode,
            "timed_out": False,
            "images": images,
        }
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        timeout_msg = f"Execution timed out after {timeout}s."
        stderr = f"{stderr}\n{timeout_msg}".strip() if stderr else timeout_msg
        return {
            "stdout": stdout,
            "stderr": stderr,
            "exit_code": 124,
            "timed_out": True,
            "images": [],
        }


def record_run(
    db_path: str | Path,
    lesson_id: str,
    code: str,
    stdout: str,
    stderr: str,
    exit_code: int,
) -> dict[str, Any]:
    """Persist a code execution result in the runs table."""
    created_at = datetime.now(timezone.utc).isoformat()
    with _connect(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO runs (lesson_id, code, stdout, stderr, exit_code, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (lesson_id, code, stdout, stderr, exit_code, created_at),
        )
        run_id = cur.lastrowid
    return {
        "id": run_id,
        "lesson_id": lesson_id,
        "code": code,
        "stdout": stdout,
        "stderr": stderr,
        "exit_code": exit_code,
        "created_at": created_at,
    }


def get_runs(
    db_path: str | Path,
    lesson_id: str | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    """Fetch recorded runs, optionally filtered by lesson_id."""
    with _connect(db_path) as conn:
        if lesson_id:
            rows = conn.execute(
                """
                SELECT id, lesson_id, code, stdout, stderr, exit_code, created_at
                FROM runs
                WHERE lesson_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (lesson_id, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, lesson_id, code, stdout, stderr, exit_code, created_at
                FROM runs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
    return [dict(row) for row in rows]


def clear_runs(db_path: str | Path, lesson_id: str | None = None) -> int:
    """Delete run history, optionally scoped to a single lesson_id."""
    with _connect(db_path) as conn:
        if lesson_id:
            cur = conn.execute("DELETE FROM runs WHERE lesson_id = ?", (lesson_id,))
        else:
            cur = conn.execute("DELETE FROM runs")
        return cur.rowcount


def get_progress(db_path: str | Path) -> dict[str, Any]:
    """Return completed lessons and SM-2 flashcard state."""
    with _connect(db_path) as conn:
        lesson_rows = conn.execute(
            "SELECT lesson_id FROM progress WHERE completed = 1 ORDER BY lesson_id ASC"
        ).fetchall()
        card_rows = conn.execute(
            "SELECT lesson_id, card_idx, interval, ease, next_due FROM sm2_cards ORDER BY lesson_id ASC, card_idx ASC"
        ).fetchall()
    return {
        "completed_lessons": [row["lesson_id"] for row in lesson_rows],
        "sm2_cards": [dict(row) for row in card_rows],
    }


def save_progress(
    db_path: str | Path,
    *,
    lesson_id: str | None = None,
    completed: bool = True,
    completed_lessons: list[str] | None = None,
    sm2_cards: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Update completed lessons and/or SM-2 flashcard state."""
    now = datetime.now(timezone.utc).isoformat()
    with _connect(db_path) as conn:
        if lesson_id is not None:
            if completed:
                conn.execute(
                    """
                    INSERT INTO progress (lesson_id, completed, updated_at)
                    VALUES (?, 1, ?)
                    ON CONFLICT(lesson_id) DO UPDATE SET completed = 1, updated_at = excluded.updated_at
                    """,
                    (lesson_id, now),
                )
            else:
                conn.execute("DELETE FROM progress WHERE lesson_id = ?", (lesson_id,))

        if completed_lessons is not None:
            conn.execute("DELETE FROM progress")
            for lid in completed_lessons:
                conn.execute(
                    """
                    INSERT INTO progress (lesson_id, completed, updated_at)
                    VALUES (?, 1, ?)
                    ON CONFLICT(lesson_id) DO UPDATE SET completed = 1, updated_at = excluded.updated_at
                    """,
                    (lid, now),
                )

        if sm2_cards is not None:
            for card in sm2_cards:
                conn.execute(
                    """
                    INSERT INTO sm2_cards (lesson_id, card_idx, interval, ease, next_due, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(lesson_id, card_idx) DO UPDATE SET
                        interval = excluded.interval,
                        ease = excluded.ease,
                        next_due = excluded.next_due,
                        updated_at = excluded.updated_at
                    """,
                    (
                        str(card.get("lesson_id") or lesson_id or ""),
                        int(card["card_idx"]),
                        float(card["interval"]),
                        float(card["ease"]),
                        str(card["next_due"]),
                        now,
                    ),
                )
    return get_progress(db_path)


def reset_personal_data(db_path: str | Path) -> None:
    """Reset all personal progress, SM-2 cards, and run history."""
    with _connect(db_path) as conn:
        conn.execute("DELETE FROM runs")
        conn.execute("DELETE FROM progress")
        conn.execute("DELETE FROM sm2_cards")


def current_week_id() -> str:
    """Return the current ISO year-week string formatted as YYYY-WW."""
    return date.today().strftime("%G-%V")


def _resolve_journal_path(workspace_dir: str | Path, week: str | None = None) -> tuple[str, Path, Path]:
    week_id = week or current_week_id()
    if not JOURNAL_WEEK_RE.match(week_id):
        raise ValueError(f"Invalid week format '{week_id}'. Expected YYYY-WW (e.g. 2026-52).")
    journal_dir = (Path(workspace_dir) / JOURNAL_REL_DIR).resolve()
    target = (journal_dir / f"{week_id}.md").resolve()
    if target.parent != journal_dir:
        raise ValueError("Invalid journal path.")
    return week_id, journal_dir, target


def read_journal(workspace_dir: str | Path, week: str | None = None) -> dict[str, Any]:
    """Read a weekly journal markdown file safely from 13-learning-management/journal/."""
    week_id, journal_dir, target = _resolve_journal_path(workspace_dir, week)
    content = target.read_text(encoding="utf-8") if target.is_file() else ""
    weeks: list[str] = []
    if journal_dir.is_dir():
        weeks = sorted(
            p.stem for p in journal_dir.glob("*.md") if p.name != "README.md" and JOURNAL_WEEK_RE.match(p.stem)
        )
    return {
        "week": week_id,
        "path": f"{JOURNAL_REL_DIR.as_posix()}/{week_id}.md",
        "content": content,
        "exists": target.is_file(),
        "weeks": weeks,
    }


def write_journal(workspace_dir: str | Path, content: str, week: str | None = None) -> dict[str, Any]:
    """Write a weekly journal markdown file safely inside 13-learning-management/journal/."""
    week_id, journal_dir, target = _resolve_journal_path(workspace_dir, week)
    journal_dir.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return {
        "week": week_id,
        "path": f"{JOURNAL_REL_DIR.as_posix()}/{week_id}.md",
        "content": content,
        "exists": True,
    }
