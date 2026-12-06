from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import uuid
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "workspace"
UPLOADS, OUTPUTS = WORK / "uploads", WORK / "outputs"
for directory in (UPLOADS, OUTPUTS):
    directory.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="INSTA-AI Studio", version="0.1.0")
app.mount("/static", StaticFiles(directory=ROOT / "app" / "static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def index():
    return (ROOT / "app" / "templates" / "index.html").read_text(encoding="utf-8")


@app.get("/api/health")
async def health():
    return {"ok": True, "ffmpeg": bool(shutil.which("ffmpeg")), "version": app.version}


@app.post("/api/upload")
async def upload(video: UploadFile = File(...)):
    suffix = Path(video.filename or "").suffix.lower()
    if suffix not in {".mp4", ".mov", ".m4v", ".webm", ".mkv"}:
        raise HTTPException(400, "Choose an MP4, MOV, M4V, WebM, or MKV video.")
    project = uuid.uuid4().hex[:16]
    target = UPLOADS / f"{project}{suffix}"
    size = 0
    try:
        with target.open("wb") as output:
            while chunk := await video.read(1024 * 1024):
                size += len(chunk)
                if size > 300 * 1024 * 1024:
                    raise HTTPException(413, "Maximum upload size is 300 MB.")
                output.write(chunk)
    except Exception:
        target.unlink(missing_ok=True)
        raise
    return {"project_id": project, "filename": video.filename, "size_bytes": size}


class PlanInput(BaseModel):
    prompt: str = Field(min_length=3, max_length=2000)


@app.post("/api/plan")
async def plan_edit(body: PlanInput, x_gemini_api_key: str = Header(default="")) -> dict[str, Any]:
    if len(x_gemini_api_key) < 10:
        raise HTTPException(400, "Enter your Gemini API key in Settings.")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    prompt = (
        "You are a professional short-form video editor. Return JSON only with fields: "
        "title (string), trim_start (number seconds, default 0), trim_end (number seconds, "
        "0 means use the full clip), speed (number from 0.5 to 2), overlay (string up to 60 chars), "
        "editing_notes (array of up to 5 short strings), caption (string), hashtags (array of up to 8 strings). "
        "Do not claim to have seen the uploaded footage. Give conservative editable suggestions. "
        "The video is for a general audience. Creative brief: " + body.prompt
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.45},
    }
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": x_gemini_api_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=50) as response:
            response_data = json.loads(response.read().decode("utf-8"))
        raw = response_data["candidates"][0]["content"]["parts"][0]["text"]
        result = json.loads(raw)
        result["trim_start"] = max(0.0, float(result.get("trim_start", 0)))
        result["trim_end"] = max(0.0, float(result.get("trim_end", 0)))
        result["speed"] = min(2.0, max(0.5, float(result.get("speed", 1))))
        result["overlay"] = str(result.get("overlay", ""))[:60]
        result["editing_notes"] = [str(x)[:180] for x in result.get("editing_notes", [])[:5]]
        result["caption"] = str(result.get("caption", ""))[:2200]
        result["hashtags"] = [str(x)[:40] for x in result.get("hashtags", [])[:8]]
        return result
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:500]
        raise HTTPException(502, f"Gemini returned HTTP {exc.code}: {detail}")
    except (KeyError, IndexError, ValueError, TypeError, json.JSONDecodeError) as exc:
        raise HTTPException(502, f"Gemini response could not be parsed: {exc}")
    except Exception as exc:
        raise HTTPException(502, f"Gemini request failed: {exc}")


class RenderInput(BaseModel):
    project_id: str = Field(pattern=r"^[a-f0-9]{16}$")
    trim_start: float = Field(default=0, ge=0, le=3600)
    trim_end: float = Field(default=0, ge=0, le=3600)
    speed: float = Field(default=1, ge=0.5, le=2)
    overlay: str = Field(default="", max_length=60)


@app.post("/api/render")
async def render(body: RenderInput):
    if not shutil.which("ffmpeg"):
        raise HTTPException(503, "FFmpeg is missing. Install FFmpeg, then restart INSTA-AI.")
    sources = list(UPLOADS.glob(body.project_id + ".*"))
    if not sources:
        raise HTTPException(404, "Upload the source clip again; this temporary project was not found.")
    source = sources[0]
    output = OUTPUTS / f"{body.project_id}-reel.mp4"
    filters = ["scale=1080:1920:force_original_aspect_ratio=increase", "crop=1080:1920", "setsar=1"]
    if body.speed != 1:
        filters.append(f"setpts={1 / body.speed:.6f}*PTS")
    command = ["ffmpeg", "-y", "-ss", str(body.trim_start), "-i", str(source)]
    if body.trim_end > body.trim_start:
        command += ["-t", str(body.trim_end - body.trim_start)]
    if body.overlay.strip():
        textfile = WORK / f"{body.project_id}-overlay.txt"
        textfile.write_text(body.overlay.replace("\\", "\\\\"), encoding="utf-8")
        escaped = str(textfile).replace("\\", "/").replace(":", "\\:")
        filters.append(f"drawtext=textfile='{escaped}':fontcolor=white:fontsize=58:borderw=3:bordercolor=black:x=(w-text_w)/2:y=h*0.12")
    command += ["-vf", ",".join(filters), "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "23", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(output)]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Render timed out. Try a shorter or smaller clip.")
    if result.returncode:
        raise HTTPException(500, "FFmpeg error: " + result.stderr[-1000:])
    return {"download_url": f"/api/download/{output.name}", "filename": output.name}


@app.get("/api/download/{filename}")
async def download(filename: str):
    if not re.fullmatch(r"[a-f0-9]{16}-reel\.mp4", filename):
        raise HTTPException(400, "Invalid output name.")
    path = OUTPUTS / filename
    if not path.is_file():
        raise HTTPException(404, "Rendered file not found.")
    return FileResponse(path, media_type="video/mp4", filename=filename)
