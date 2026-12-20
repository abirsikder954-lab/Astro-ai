
import os
import logging
from flask import Flask, render_template, request, jsonify
from openai import OpenAI

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024

logging.basicConfig(level=logging.INFO)

def get_client():
    key = os.getenv("AI_API_KEY")
    if not key:
        raise RuntimeError("AI_API_KEY is missing")

    base_url = os.getenv("AI_BASE_URL", "").strip()

    if not base_url:
        raise RuntimeError("AI_BASE_URL is missing for this custom provider")

    return OpenAI(
        api_key=key,
        base_url=base_url,
        timeout=60.0,
        max_retries=1
    )

@app.get("/")
def home():
    return render_template(
        "index.html",
        model=os.getenv("AI_MODEL", "gpt-6.1-sol")
    )

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])

    if not isinstance(messages, list) or not messages:
        return jsonify(error="Please enter a message."), 400

    conversation = []

    for item in messages[-30:]:
        if not isinstance(item, dict):
            continue

        role = item.get("role")
        content = item.get("content")

        if role in ("user", "assistant") and isinstance(content, str):
            conversation.append({
                "role": role,
                "content": content[:8000]
            })

    if not conversation:
        return jsonify(error="Invalid messages."), 400

    try:
        client = get_client()

        response = client.responses.create(
            model=os.getenv("AI_MODEL", "gpt-6.1-sol"),
            instructions=(
                "You are ASTRO AI, a helpful and friendly AI assistant."
            ),
            input=conversation,
            store=False
        )

        return jsonify(reply=response.output_text)

    except Exception:
        app.logger.exception("ASTRO AI provider request failed")
        return jsonify(
            error="AI provider request failed. Check Render Logs."
        ), 502

@app.get("/health")
def health():
    return jsonify(status="ok", app="ASTRO AI")

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000"))
    )
