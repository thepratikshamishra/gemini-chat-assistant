"""
Gemini Chat Assistant
----------------------
A Flask web app that integrates Google's Gemini API with:
  1. Conversation memory — remembers prior messages within a session.
  2. Real-time data retrieval — grounded with Google Search via Gemini's
     native search tool, so it can answer questions like "current price
     of Bitcoin" or "weather in Mumbai" with up-to-date information.

Built as part of the QSkill Python Development Internship (June 2026).
"""
import os
import uuid
from flask import Flask, render_template, request, jsonify, session
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-in-production")

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")

client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

SYSTEM_INSTRUCTION = (
    "You are a helpful, friendly AI assistant. Keep answers clear and concise. "
    "When a question depends on real-time or recent information (prices, weather, "
    "news, scores, current events), use the Google Search tool to look it up rather "
    "than relying on memory, and mention that the information is current."
)

# In-memory store: { session_id: [ {role, text} , ... ] }
# Fine for a demo/portfolio app. Swap for a database for production use.
conversations: dict[str, list[dict]] = {}
MAX_TURNS = 20  # cap stored turns per session to keep things light


def get_session_id() -> str:
    if "sid" not in session:
        session["sid"] = str(uuid.uuid4())
    return session["sid"]


def get_history(sid: str) -> list[dict]:
    return conversations.setdefault(sid, [])


def build_contents(history: list[dict]) -> list[types.Content]:
    """Convert our stored history into Gemini API Content objects."""
    contents = []
    for turn in history:
        role = "model" if turn["role"] == "assistant" else "user"
        contents.append(
            types.Content(role=role, parts=[types.Part(text=turn["text"])])
        )
    return contents


def call_gemini(history: list[dict], user_message: str) -> dict:
    """Send the conversation + new message to Gemini with Search grounding enabled."""
    if client is None:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to your .env file to enable the assistant."
        )

    contents = build_contents(history)
    contents.append(types.Content(role="user", parts=[types.Part(text=user_message)]))

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=[types.Tool(google_search=types.GoogleSearch())],
        temperature=0.7,
    )

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=config,
    )

    answer = response.text or ""

    # Extract grounding sources (web pages used for real-time info), if any
    sources = []
    try:
        candidate = response.candidates[0]
        grounding = getattr(candidate, "grounding_metadata", None)
        if grounding and grounding.grounding_chunks:
            for chunk in grounding.grounding_chunks:
                web = getattr(chunk, "web", None)
                if web and web.uri:
                    sources.append({"title": web.title or web.uri, "uri": web.uri})
    except (AttributeError, IndexError):
        pass

    return {"answer": answer, "sources": sources}


@app.route("/")
def index():
    sid = get_session_id()
    history = get_history(sid)
    return render_template(
        "index.html",
        history=history,
        configured=client is not None,
    )


@app.route("/chat", methods=["POST"])
def chat():
    if client is None:
        return jsonify({
            "error": "GEMINI_API_KEY is not configured on the server. "
                     "Add it to a .env file and restart the app."
        }), 503

    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()

    if not message:
        return jsonify({"error": "Please enter a message."}), 400
    if len(message) > 4000:
        return jsonify({"error": "Message is too long (max 4000 characters)."}), 400

    sid = get_session_id()
    history = get_history(sid)

    try:
        result = call_gemini(history, message)
    except Exception as exc:  # surface a clean error to the frontend
        return jsonify({"error": f"Gemini API error: {exc}"}), 502

    history.append({"role": "user", "text": message})
    history.append({"role": "assistant", "text": result["answer"]})

    if len(history) > MAX_TURNS * 2:
        conversations[sid] = history[-MAX_TURNS * 2:]

    return jsonify({
        "answer": result["answer"],
        "sources": result["sources"],
    })


@app.route("/reset", methods=["POST"])
def reset():
    sid = get_session_id()
    conversations[sid] = []
    return jsonify({"status": "cleared"})


@app.route("/health")
def health():
    return jsonify({"status": "ok", "gemini_configured": client is not None})


if __name__ == "__main__":
    app.run(debug=True)
