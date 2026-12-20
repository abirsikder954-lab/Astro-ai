# ASTRO AI V2

A responsive AI chat website with ASTRO branding, mobile layout, recent chat history in the browser, suggested prompts, and a Flask backend.

## Render configuration
Set `AI_API_KEY`, `AI_BASE_URL`, and `AI_MODEL` in Render → Environment.
- `AI_API_KEY`: provider key (never commit it).
- `AI_BASE_URL`: exact documented base URL for your provider's OpenAI-compatible API.
- `AI_MODEL`: exact model identifier supported by your provider (currently configured as `gpt-6.1-sol`).

This version uses the OpenAI-compatible Responses API (`client.responses.create`). Your provider must explicitly support that API endpoint and request format. If it only supports Chat Completions, the backend must be adapted to that format.

## Deploy
Connect this repository to Render as a Python Web Service.
Build: `pip install -r requirements.txt`
Start: `gunicorn app:app`

If using the existing repository's `extracted/` folder, either copy the contents of this project into that folder or set Render's Root Directory to `extracted` and place these files there. The root-level `render.yaml` in this package can be used as a Blueprint.
