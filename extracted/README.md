# ASTRO AI

A small Flask-based AI chat website designed for deployment on Render.

## Configure the provider

Set these environment variables in Render (Dashboard → your service → Environment):

- `AI_API_KEY` — your secret API key.
- `AI_BASE_URL` — optional. Leave blank for the official OpenAI API; for another OpenAI-compatible provider, enter its documented API base URL.
- `AI_MODEL` — the exact model ID supported by your provider.

Do not put secrets in source code, HTML, GitHub, screenshots, or chat messages. If a key has already been exposed, revoke it and create a replacement.

## Deploy on Render

1. Upload this project to a GitHub repository.
2. In Render, choose **New → Web Service** and connect the repository.
3. Use build command: `pip install -r requirements.txt`
4. Use start command: `gunicorn app:app`
5. Add the three environment variables above in Render. Set `AI_API_KEY` to your new key.
6. Deploy. Open the generated `onrender.com` URL.

`render.yaml` is included as an optional Blueprint configuration.

## Notes

This starter uses the OpenAI-compatible Chat Completions API. A provider that only supports the Responses API, or uses a different request format, may need a small adapter in `app.py`. Confirm the provider's documented base URL and exact model ID before deployment. The server does not expose the API key to the browser.
