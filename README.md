# INSTA-AI Studio

A free-first Instagram Reels creator and editing workspace.

## AI provider
- **Gemini only** for the app's optional AI planning features. You supply a Google AI Studio API key; free quota and availability are controlled by Google and can change.
- **ChatGPT assistance** happens in your ChatGPT conversation: use the project-brief handoff to ask for concepts, hooks, scripts, captions, and editing advice.
- No paid API providers are included. This app does not call the ChatGPT website as an API, and it does not require an OpenAI API key.

## Free-first editing
The intended editing engine is FFmpeg (open source). The app should let you upload a clip, describe the desired Reel, receive a Gemini edit plan, review the settings, render a vertical video, and download it.

## Honest limitations
Instagram's private trending feed is not available as a free public API. Trend research should use public sources and user-provided trend links rather than pretending to read private Instagram data.
Automatic Instagram publishing requires Meta's official API, account eligibility, permissions, and setup. The first release should export the video and caption for manual publishing rather than automate browser login.
Gemini free-tier limits are not guaranteed to be unlimited and may change.

## Security
Never commit API keys. Keep the Gemini key in session memory or a local environment secret. Do not expose an unauthenticated development server publicly. Treat uploaded media as temporary and delete it when no longer needed.

## Development status
This repository is being initialized. Features must be tested before being described as complete.
