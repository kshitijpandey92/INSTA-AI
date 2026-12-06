# INSTA-AI Studio

A topic-first, free-first Instagram Reel production app.

## Current workflow

1. Enter a topic and provide your Google Gemini API key.
2. Gemini creates a short-form script, hook, five scene concepts, caption, and hashtags.
3. Edge TTS generates spoken narration.
4. FFmpeg automatically renders a vertical 1080 × 1920 MP4 with scene cards and narration.
5. Download the finished Reel and manually upload it to Instagram.

No footage upload or manual timeline editing is required for this workflow.

## Providers and costs

- **Gemini** is the only external generative AI provider used for planning and writing.
- **Edge TTS** generates narration through Microsoft's online text-to-speech service; it is not another LLM provider and requires internet access. Its availability and terms can change.
- **FFmpeg** renders the video.
- ChatGPT can help plan and improve the product in this conversation. The app does not call the ChatGPT website as an API and does not require an OpenAI API key.
- Gemini free quota is controlled by Google and is not unlimited.

## Visuals: current honest scope

This release creates animated-style scene cards with text and generated narration. It does not yet generate photorealistic AI images, download stock footage, add background music, or create complex motion graphics. Those are later upgrades; no fake footage or media sourcing is claimed.

## Run in GitHub Codespaces

The Dev Container installs Python dependencies and FFmpeg when created or rebuilt.

~~~bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
~~~

Open port 8000 in the Codespaces Ports tab.

## Security

The Gemini key is sent in a request header and is not written to repository files. Never paste API keys into source code or commit them. Generated work files are temporary under `workspace/` and are excluded from Git.

## Instagram publishing

This release exports a ready-to-upload MP4; it does not log into Instagram or publish automatically. Official publishing requires eligible Meta account setup and permissions.

## License

MIT
