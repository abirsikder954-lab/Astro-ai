import os
from flask import Flask, render_template, request, jsonify
from openai import OpenAI

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

def get_client():
    api_key = os.getenv("AI_API_KEY")
    if not api_key:
        raise RuntimeError("AI_API_KEY is not configured on the server.")
    base_url = os.getenv("AI_BASE_URL") or None
    return OpenAI(api_key=api_key, base_url=base_url)

@app.get("/")
def home():
    return render_template("index.html", model=os.getenv("AI_MODEL", "gpt-6"))

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])
    if not isinstance(messages, list) or not messages or len(messages) > 30:
        return jsonify(error="Please send a valid chat history."), 400

    safe_messages = [{"role": "system", "content": "You are ASTRO AI, a helpful, clear, and friendly assistant."}]
    for item in messages:
        if not isinstance(item, dict):
            continue
        role, content = item.get("role"), item.get("content")
        if role not in ("user", "assistant") or not isinstance(content, str):
            continue
        safe_messages.append({"role": role, "content": content[:8000]})

    if len(safe_messages) < 2:
        return jsonify(error="Enter a message first."), 400

    try:
        client = get_client()
        response = client.chat.completions.create(
            model=os.getenv("AI_MODEL", "gpt-6"),
            messages=safe_messages,
            temperature=0.7,
        )
        answer = response.choices[0].message.content or ""
        return jsonify(reply=answer)
    except Exception as exc:
        # Keep provider details and secrets out of the browser response.
        app.logger.exception("AI provider request failed")
        return jsonify(error="The AI request failed. Check the server logs and provider settings."), 502

@app.get("/health")
def health():
    return jsonify(status="ok", app="ASTRO AI")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
