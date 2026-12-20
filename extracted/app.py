import os
import logging
from flask import Flask, render_template, request, jsonify
from openai import OpenAI

logging.basicConfig(level=logging.INFO)
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

def get_client():
    api_key = os.getenv("AI_API_KEY", "").strip()
    base_url = os.getenv("AI_BASE_URL", "").strip()
    if not api_key:
        raise RuntimeError("AI_API_KEY is not configured in Render Environment.")
    if not base_url:
        raise RuntimeError("AI_BASE_URL is not configured. Add your provider's documented API base URL.")
    return OpenAI(api_key=api_key, base_url=base_url, timeout=90.0, max_retries=1)

@app.get("/")
def index():
    return render_template("index.html", model=os.getenv("AI_MODEL", "gpt-6.1-sol"))

@app.get("/health")
def health():
    return jsonify(status="ok", app="ASTRO AI", version="2.0")

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages")
    if not isinstance(messages, list) or not messages:
        return jsonify(error="Please enter a message."), 400
    if len(messages) > 40:
        messages = messages[-40:]

    conversation = []
    for item in messages:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role in ("user", "assistant") and isinstance(content, str):
            content = content.strip()
            if content:
                conversation.append({"role": role, "content": content[:12000]})
    if not conversation or conversation[-1]["role"] != "user":
        return jsonify(error="The last message must be a user message."), 400

    try:
        client = get_client()
        response = client.responses.create(
            model=os.getenv("AI_MODEL", "gpt-6.1-sol"),
            instructions=(
                "You are ASTRO AI, a helpful, accurate, friendly assistant. "
                "Be clear and structured. If you are unsure, say so. "
                "Do not claim access to tools or capabilities that are not available."
            ),
            input=conversation,
            store=False
        )
        answer = getattr(response, "output_text", "") or ""
        if not answer:
            raise RuntimeError("Provider returned an empty response.")
        return jsonify(reply=answer)
    except Exception as exc:
        # Full diagnostics stay in Render logs; never send provider secrets to the browser.
        app.logger.exception("ASTRO AI request failed: %s", type(exc).__name__)
        message = str(exc).lower()
        if "insufficient_balance" in message or "insufficient_quota" in message or "402" in message:
            public_error = "Your API provider account has no available balance or quota. Top up the provider account, then try again."
            status = 402
        elif "401" in message or "authentication" in message:
            public_error = "The API key was rejected. Check the AI_API_KEY in Render Environment."
            status = 502
        elif "404" in message or "model" in message and "not found" in message:
            public_error = "The model ID or API endpoint was not found. Check AI_MODEL and AI_BASE_URL."
            status = 502
        else:
            public_error = "The AI provider request failed. Check the Render application logs and provider API documentation."
            status = 502
        return jsonify(error=public_error), status

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
