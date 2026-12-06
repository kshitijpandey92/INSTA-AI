from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import uuid
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from fastapi import HTTPException

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "workspace"
OUTPUTS = WORK / "outputs"
OUTPUTS.mkdir(parents=True, exist_ok=True)
PALETTES = ["0x14213d", "0x243b53", "0x283618", "0x3c1642", "0x1b263b", "0x264653"]


def _run(command: list[str], timeout: int = 900) -> str:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise HTTPException(504, "Video production timed out. Try a shorter topic.") from exc
    if result.returncode:
        raise HTTPException(500, "Production step failed: " + result.stderr[-1200:])
    return result.stdout


def _gemini_plan(topic: str, api_key: str) -> dict[str, Any]:
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    prompt = (
        "You are an expert short-form educational video producer. Create an original, factual, "
        "engaging Instagram Reel for a general audience from this topic: " + topic + ". "
        "Return JSON only with: title (max 70 chars), hook (max 100 chars), "
        "narration (natural spoken script, 90-130 words), "
        "scenes (exactly 5 objects, each with headline (max 42 chars), "
        "on_screen (max 70 chars), visual_direction (short visual idea)), "
        "caption (max 500 chars), hashtags (array of 6 strings). "
        "Make the narration flow naturally and ensure each scene supports it. "
        "Do not invent statistics or present uncertain claims as facts. "
        "No copyrighted lyrics or copied scripts."
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}],
               "generationConfig": {"responseMimeType": "application/json", "temperature": 0.65}}
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
        plan = json.loads(data["candidates"][0]["content"]["parts"][0]["text"])
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:500]
        raise HTTPException(502, f"Gemini returned HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise HTTPException(502, f"Could not reach Gemini: {exc}") from exc
    except (KeyError, IndexError, ValueError, TypeError) as exc:
        raise HTTPException(502, f"Gemini returned an unreadable production plan: {exc}") from exc

    scenes = plan.get("scenes")
    if not isinstance(scenes, list) or len(scenes) < 3:
        raise HTTPException(502, "Gemini did not return enough scenes. Please try again.")
    plan["title"] = str(plan.get("title", topic))[:70]
    plan["hook"] = str(plan.get("hook", topic))[:100]
    plan["narration"] = str(plan.get("narration", ""))[:2500]
    plan["scenes"] = [
        {"headline": str(s.get("headline", "Did you know?"))[:42],
         "on_screen": str(s.get("on_screen", ""))[:70],
         "visual_direction": str(s.get("visual_direction", ""))[:180]}
        for s in scenes[:6] if isinstance(s, dict)]
    plan["caption"] = str(plan.get("caption", ""))[:500]
    plan["hashtags"] = [str(tag)[:40] for tag in plan.get("hashtags", [])[:8]]
    if not plan["narration"].strip():
        raise HTTPException(502, "Gemini returned an empty narration. Please try again.")
    return plan


def create_reel(topic: str, api_key: str) -> dict[str, Any]:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise HTTPException(503, "FFmpeg and FFprobe must be installed in this Codespace. Rebuild the Dev Container.")
    if len(api_key) < 10:
        raise HTTPException(400, "Enter your Gemini API key.")
    plan = _gemini_plan(topic, api_key)
    project = uuid.uuid4().hex[:16]
    project_dir = WORK / project
    project_dir.mkdir(parents=True, exist_ok=True)
    audio, video_list = project_dir / "narration.mp3", project_dir / "clips.txt"
    combined, output = project_dir / "visuals.mp4", OUTPUTS / f"{project}-reel.mp4"

    _run([sys.executable, "-m", "edge_tts", "--voice",
          os.getenv("TTS_VOICE", "en-US-AriaNeural"),
          "--text", plan["narration"].replace("\n", " ").strip(),
          "--write-media", str(audio)], timeout=180)
    duration_text = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=noprint_wrappers=1:nokey=1", str(audio)], 30).strip()
    try:
        duration = max(12.0, min(75.0, float(duration_text)))
    except ValueError as exc:
        raise HTTPException(500, "Could not determine generated narration duration.") from exc

    scenes, concat_lines = plan["scenes"], []
    per_scene = duration / len(scenes)
    for index, scene in enumerate(scenes):
        headline_file, subline_file = project_dir / f"headline-{index}.txt", project_dir / f"subline-{index}.txt"
        headline_file.write_text(scene["headline"], encoding="utf-8")
        subline_file.write_text(scene["on_screen"], encoding="utf-8")
        clip = project_dir / f"scene-{index}.mp4"
        color = PALETTES[index % len(PALETTES)]
        vf = (
            "drawtext=font='DejaVu Sans':textfile='" + str(headline_file) +
            "':fontcolor=white:fontsize=76:line_spacing=18:borderw=2:bordercolor=black@0.35:"
            "x=(w-text_w)/2:y=h*0.30,"
            "drawtext=font='DejaVu Sans':textfile='" + str(subline_file) +
            "':fontcolor=white:fontsize=43:line_spacing=12:borderw=1:bordercolor=black@0.3:"
            "x=(w-text_w)/2:y=h*0.52")
        _run(["ffmpeg", "-y", "-f", "lavfi", "-i",
              f"color=c={color}:s=1080x1920:r=30:d={per_scene:.3f}",
              "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast",
              "-pix_fmt", "yuv420p", "-t", f"{per_scene:.3f}", str(clip)], 180)
        concat_lines.append(f"file '{clip.as_posix()}'")
    video_list.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(video_list),
          "-c", "copy", str(combined)], 180)
    _run(["ffmpeg", "-y", "-i", str(combined), "-i", str(audio),
          "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
          "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(output)], 180)
    return {"project_id": project, "title": plan["title"], "hook": plan["hook"],
            "narration": plan["narration"], "scenes": scenes, "caption": plan["caption"],
            "hashtags": plan["hashtags"], "filename": output.name,
            "download_url": f"/api/download/{output.name}",
            "duration_seconds": round(duration, 1), "format": "1080x1920 MP4",
            "visual_style": "Animated motion-graphics scene cards with generated narration"}
