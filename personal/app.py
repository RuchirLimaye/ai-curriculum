"""FastAPI backend for Personal Studio Edition."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from personal.core import (
    clear_runs,
    default_db_path,
    default_workspace_dir,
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

DB_PATH = default_db_path()
WORKSPACE_DIR = default_workspace_dir()


class RunRequest(BaseModel):
    lesson_id: str = Field(..., min_length=1)
    code: str


class SM2Card(BaseModel):
    lesson_id: str = ""
    card_idx: int
    interval: float
    ease: float
    next_due: str


class ProgressRequest(BaseModel):
    lesson_id: str | None = None
    completed: bool = True
    completed_lessons: list[str] | None = None
    sm2_cards: list[SM2Card] | None = None


class JournalWriteRequest(BaseModel):
    week: str | None = None
    content: str


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db(DB_PATH)
    yield


app = FastAPI(title="Personal Studio Edition", lifespan=lifespan)


@app.get("/api/mode")
def api_mode() -> dict[str, Any]:
    return {
        "mode": "personal",
        "features": ["runner", "history", "sm2", "journal", "reset"],
    }


@app.post("/api/run")
def api_run(req: RunRequest) -> dict[str, Any]:
    init_db(DB_PATH)
    result = run_python_code(req.code, timeout=10)
    saved = record_run(
        DB_PATH,
        lesson_id=req.lesson_id,
        code=req.code,
        stdout=result["stdout"],
        stderr=result["stderr"],
        exit_code=result["exit_code"],
    )
    saved["timed_out"] = result["timed_out"]
    saved["images"] = result.get("images", [])
    return saved


@app.get("/api/runs")
def api_get_runs(
    lesson_id: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
) -> dict[str, Any]:
    init_db(DB_PATH)
    return {"runs": get_runs(DB_PATH, lesson_id=lesson_id, limit=limit)}


@app.delete("/api/runs")
def api_delete_runs(lesson_id: str | None = Query(default=None)) -> dict[str, int]:
    init_db(DB_PATH)
    deleted = clear_runs(DB_PATH, lesson_id=lesson_id)
    return {"deleted": deleted}


@app.get("/api/progress")
def api_get_progress() -> dict[str, Any]:
    init_db(DB_PATH)
    return get_progress(DB_PATH)


@app.post("/api/progress")
def api_save_progress(req: ProgressRequest) -> dict[str, Any]:
    init_db(DB_PATH)
    cards = [card.model_dump() for card in req.sm2_cards] if req.sm2_cards is not None else None
    return save_progress(
        DB_PATH,
        lesson_id=req.lesson_id,
        completed=req.completed,
        completed_lessons=req.completed_lessons,
        sm2_cards=cards,
    )


@app.post("/api/reset")
def api_reset() -> dict[str, Any]:
    init_db(DB_PATH)
    reset_personal_data(DB_PATH)
    return {"status": "reset", "progress": get_progress(DB_PATH)}


@app.get("/api/journal")
def api_get_journal(week: str | None = Query(default=None)) -> dict[str, Any]:
    try:
        return read_journal(WORKSPACE_DIR, week=week)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/journal")
def api_write_journal(req: JournalWriteRequest) -> dict[str, Any]:
    try:
        return write_journal(WORKSPACE_DIR, content=req.content, week=req.week)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _resolve_dist_dir() -> Path | None:
    candidates = [
        Path("/app/web/dist"),
        Path(__file__).resolve().parent.parent / "web" / "dist",
    ]
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    return None


_dist_dir = _resolve_dist_dir()
if _dist_dir is not None:
    app.mount("/", StaticFiles(directory=str(_dist_dir), html=True), name="static")
