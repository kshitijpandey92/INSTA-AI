from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.producer import create_reel, OUTPUTS

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="INSTA-AI Studio", version="0.2.0")
app.mount("/static", StaticFiles(directory=ROOT / "app" / "static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def index():
    return (ROOT / "app" / "templates" / "index.html").read_text(encoding="utf-8")


@app.get("/api/health")
async def health():
    return {"ok": True, "ffmpeg": bool(shutil.which("ffmpeg")),
            "ffprobe": bool(shutil.which("ffprobe")), "version": app.version}


class CreateInput(BaseModel):
    topic: str = Field(min_length=3, max_length=500)


@app.post("/api/create")
def create(body: CreateInput, x_gemini_api_key: str = Header(default="")) -> dict[str, Any]:
    return create_reel(body.topic.strip(), x_gemini_api_key)


@app.get("/api/download/{filename}")
async def download(filename: str):
    if not re.fullmatch(r"[a-f0-9]{16}-reel\\.mp4", filename):
        raise HTTPException(400, "Invalid output name.")
    path = OUTPUTS / filename
    if not path.is_file():
        raise HTTPException(404, "Rendered file not found.")
    return FileResponse(path, media_type="video/mp4", filename=filename)
