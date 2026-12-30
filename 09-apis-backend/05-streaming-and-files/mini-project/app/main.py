import asyncio
import json
import os
import tempfile
import uuid
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

MAX_BYTES = 1024 * 1024
CHUNK_BYTES = 64 * 1024
MAGIC = {"pdf": (b"%PDF-", ".pdf"), "png": (b"\x89PNG\r\n\x1a\n", ".png")}


def create_app(storage_dir: str | Path | None = None) -> FastAPI:
    app = FastAPI(title="AP4 Streaming and Uploads", version="1.0.0")
    app.state.storage_dir = Path(storage_dir or tempfile.gettempdir()) / "ap4-private-uploads"

    @app.get("/v1/generate")
    async def generate(prompt: str = "demo"):
        async def event_stream() -> AsyncIterator[str]:
            yield f"event: meta\ndata: {json.dumps({'request_id': uuid.uuid4().hex})}\n\n"
            try:
                for token in ("Streaming", " ", "response", "."):
                    await asyncio.sleep(0)
                    yield f"event: token\ndata: {json.dumps({'text': token})}\n\n"
                yield "event: done\ndata: {}\n\n"
            except asyncio.CancelledError:
                # A real model client must cancel/close its upstream stream here.
                raise
        return StreamingResponse(event_stream(), media_type="text/event-stream", headers={
            "Cache-Control": "no-cache", "X-Accel-Buffering": "no",
        })

    @app.post("/v1/uploads", status_code=201)
    async def upload(file: UploadFile = File(...)):
        declared = file.headers.get("content-length")
        if declared and declared.isdigit() and int(declared) > MAX_BYTES:
            raise HTTPException(413, "file too large")

        app.state.storage_dir.mkdir(parents=True, exist_ok=True)
        key = uuid.uuid4().hex
        temp_path = app.state.storage_dir / f".{key}.part"
        total = 0
        prefix = bytearray()
        try:
            with temp_path.open("xb") as out:
                while chunk := await file.read(CHUNK_BYTES):
                    total += len(chunk)
                    if total > MAX_BYTES:
                        raise HTTPException(413, "file too large")
                    if len(prefix) < 16:
                        prefix.extend(chunk[:16 - len(prefix)])
                    out.write(chunk)
            detected = next(((name, ext) for name, (magic, ext) in MAGIC.items()
                             if bytes(prefix).startswith(magic)), None)
            if detected is None:
                raise HTTPException(415, "unsupported file signature")
            kind, ext = detected
            final_path = app.state.storage_dir / f"{key}{ext}"
            os.replace(temp_path, final_path)
            return {"upload_id": key, "media_type": kind, "size_bytes": total}
        except BaseException:
            temp_path.unlink(missing_ok=True)
            raise
        finally:
            await file.close()

    return app


app = create_app()
