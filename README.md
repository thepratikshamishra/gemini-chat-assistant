# Gemini Chat Assistant

A Flask web app that integrates Google's **Gemini API** with conversation memory
and real-time data retrieval via native Google Search grounding — so it can
answer questions like "what's the current price of Bitcoin?" or "weather in
Mumbai right now?" with up-to-date information, not just what it learned during
training.

Built as part of the QSkill Python Development Internship (June 2026).

## Features

- **Conversation memory** — remembers previous user messages and Gemini's
  responses within a session, so follow-up questions have context.
- **Real-time data via Google Search grounding** — Gemini's `google_search`
  tool lets the model search the web when a question needs current
  information (prices, weather, news, scores), and the response shows the
  source links it used.
- Clean, responsive dark-themed chat UI — no frameworks, built by hand.
- Per-session history using Flask sessions (each browser tab/user gets its
  own independent conversation).
- "New Chat" button to reset the conversation.
- Graceful handling when the API key is missing or a request fails — the
  app never crashes, it shows a clear in-app message instead.
- `/health` endpoint reporting whether Gemini is configured (useful for
  deployment platforms).

## Tech Stack

**Backend:** Python, Flask, `google-genai` (official Gemini SDK)
**Frontend:** HTML5, CSS3 (custom), Vanilla JavaScript (Fetch API)
**Deployment:** Gunicorn-ready, works on Render / Railway / PythonAnywhere

## Project Structure

```
gemini-chat-assistant/
├── app.py                  # Flask app — routes, Gemini integration, history
├── templates/
│   └── index.html          # Chat UI
├── static/
│   ├── css/style.css       # Dark theme styling
│   └── js/script.js        # Frontend chat logic (Fetch API, DOM updates)
├── requirements.txt
├── Procfile                 # For Render/Heroku-style deployment
├── .env.example             # Template for your API key — copy to .env
├── .gitignore
└── README.md
```

## How It Works

1. The user sends a message from the chat box.
2. The frontend `POST`s it to `/chat` along with the session cookie.
3. The backend builds the full conversation history (all prior turns from
   this session) into Gemini's `Content` format and sends it to the model,
   along with the `google_search` tool enabled in the generation config.
4. Gemini decides on its own whether the question needs a web search — if it
   does, it performs the search and grounds its answer in the results.
5. The response (plus any source links used) is returned as JSON, rendered
   in the chat window, and appended to the stored history for future turns.

## Setup & Run Locally

### 1. Get a free Gemini API key

Go to [Google AI Studio](https://aistudio.google.com/app/apikey) and generate
a free API key.

### 2. Clone and configure

```bash
git clone https://github.com/<your-username>/gemini-chat-assistant.git
cd gemini-chat-assistant

# Create your .env file
cp .env.example .env
# then open .env and paste in your real GEMINI_API_KEY
```

### 3. Install dependencies

```bash
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Run the app

```bash
python app.py
```

Visit `http://127.0.0.1:5000`. If the API key isn't set, the app still runs
and shows a clear warning banner instead of crashing — useful for checking
the UI before you have a key.

## Deployment

Ready for Render / Railway / Heroku-style platforms out of the box.

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app` (already set in `Procfile`)
- **Set the `GEMINI_API_KEY` environment variable** in your platform's
  dashboard (never commit your real `.env` file — it's already gitignored).
- Also set `FLASK_SECRET_KEY` to a random string for session security.

## API Endpoints

| Method | Route     | Description                                          |
|--------|-----------|-------------------------------------------------------|
| GET    | `/`       | Renders the chat UI with current session history      |
| POST   | `/chat`   | Accepts `{ "message": "..." }`, returns Gemini's reply + sources |
| POST   | `/reset`  | Clears the current session's conversation history      |
| GET    | `/health` | Returns `{ "status": "ok", "gemini_configured": true/false }` |

## Notes on Real-Time Data Retrieval

This app satisfies the "real-time data via Google Search" requirement using
Gemini's **built-in Google Search grounding tool**, rather than wiring up a
separate Google Custom Search API key. This is the current recommended
approach from Google — it's simpler (one API key instead of two), more
reliable, and Gemini decides intelligently when a search is actually needed
instead of searching on every message.

## Possible Future Improvements

- Persist conversation history to a database so it survives server restarts.
- Add streaming responses (token-by-token) for a more natural typing effect.
- Add user authentication so each person has a permanent, private history.
- Show a small "Searching the web..." indicator when grounding is triggered.

## Author

Pratiksha Mishra — [github.com/thepratikshamishra](https://github.com/thepratikshamishra)
