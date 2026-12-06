# INSTA-AI Studio

A free-first Instagram Reels creator and editing workspace.

## Included in this first release
- Browser-based video upload (MP4, MOV, M4V, WebM, MKV; 300 MB cap).
- Gemini-generated edit plan: title, trim points, speed, opening overlay, caption, hashtags, and editing notes.
- Review and adjust edit settings before rendering.
- FFmpeg export as a 1080 × 1920 (9:16) MP4.
- Copy a project brief into this ChatGPT conversation for creative direction.
- Health endpoint at `/api/health`.

## AI provider: Gemini + ChatGPT here
- **Gemini is the only external AI provider.** Supply a Google AI Studio API key in the browser. The app sends it in a request header; it is not saved in the repository or server filesystem.
- **ChatGPT assistance** happens in your ChatGPT conversation. Use the project brief handoff for ideas, hooks, scripts, captions, and editing feedback.
- No paid API providers are included. This app does not call the ChatGPT website as an API and does not require an OpenAI API key.

Gemini's free quota, model availability, and eligibility are controlled by Google and may change. "Free-first" does not mean unlimited usage.

## Run locally
Requirements: Python 3.11+ and FFmpeg installed and available on PATH.

~~~bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
~~~

Open http://127.0.0.1:8000.

## Run in GitHub Codespaces
The repository includes a Dev Container configuration that installs Python dependencies and FFmpeg when a Codespace is created or rebuilt.

Start the server:

~~~bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
~~~

Open port 8000 from the Codespaces Ports tab.

## Honest limitations
- This version edits one uploaded clip at a time. Multi-clip timelines, automated beat matching, stock-footage fetching, and voice generation are not implemented yet.
- It does not scrape Instagram's private trend feed. Use public sources and trend links you provide.
- It does not auto-publish to Instagram. Official Meta publishing requires eligible account setup, permissions, and API access. This version exports the video for manual upload.
- FFmpeg must be available in the runtime for rendering.

## Security and privacy
Never commit API keys. Do not expose an unauthenticated development server publicly. Uploads and renders are temporary files under `workspace/`; delete them when finished. Only upload media you have permission to use.

## License
MIT
