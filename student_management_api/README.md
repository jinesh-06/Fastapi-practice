# Student Management and AI Chat API

A beginner-friendly FastAPI application for managing student records, storing chat messages in SQLite, and chatting with a Google Gemini assistant featuring session memory, genuine token streaming, rule-based fallback, and a browser chat interface.

## Overview

The project extends an existing SQLite-backed Student Management REST API with:

- Student CRUD endpoints (`/students`)
- Message persistence endpoints (`/messages`)
- AI chat endpoints powered by Google Gemini (`POST /chat` and `POST /chat/stream`)
- Session-scoped conversation memory limited to the latest 10 messages in SQLite
- Automatic rule-based fallback when `GEMINI_API_KEY` is missing or Gemini fails
- A vanilla HTML, CSS, and JavaScript web chat interface served at `/`

## Technology stack

- Python 3.11+
- FastAPI and Uvicorn
- SQLite and SQLAlchemy 2
- Pydantic v2
- Google Gen AI SDK (`google-genai`)
- `python-dotenv`
- Vanilla HTML, CSS, and JavaScript
- Pytest and HTTPX

## Project structure

```text
student_management_api/
├── app/
│   ├── routers/
│   │   ├── chat.py
│   │   ├── messages.py
│   │   └── students.py
│   ├── services/
│   │   ├── chat_service.py
│   │   ├── fallback_service.py
│   │   └── gemini_service.py
│   ├── static/
│   │   ├── index.html
│   │   ├── script.js
│   │   └── style.css
│   ├── __main__.py
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── tests/
│   ├── conftest.py
│   ├── test_chat.py
│   ├── test_messages.py
│   └── test_students.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Installation

Install Python 3.11 or newer and [uv](https://docs.astral.sh/uv/). From the `student_management_api` directory, install runtime and test dependencies:

```powershell
uv sync --all-groups
```

If you prefer `pip` with a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Obtaining a Gemini API key

1. Sign in to [Google AI Studio](https://aistudio.google.com/).
2. Open the API keys page (`Get API key`).
3. Create an API key for your project and copy it.
4. Keep the key private and never commit `.env` to version control.

## Environment variable configuration

Copy `.env.example` to `.env` (or update the existing local `.env` file, which is gitignored):

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

- `GEMINI_API_KEY`: Your Google Gemini API key. Leave blank if you want to run with rule-based fallback only.
- `GEMINI_MODEL`: The Gemini model name passed to `google-genai` (defaults to `gemini-2.5-flash`).

## Starting the FastAPI server

Start the development server with auto-reload:

```powershell
uv run uvicorn app.main:app --reload
```

You can also run the package directly:

```powershell
uv run python -m app
```

When the server starts, `ensure_schema` creates missing tables in `student_management.db` and safely adds `session_id` and `role` columns if an older `messages` table already exists.

## Opening the web frontend and API docs

- Web Chat UI: <http://127.0.0.1:8000/>
- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>
- Health check: <http://127.0.0.1:8000/health>

The browser UI generates and stores a `session_id` in `localStorage`, sends requests to `POST /chat/stream`, renders chunks progressively with `fetch()` and `ReadableStream.getReader()`, and shows whether Gemini or the fallback service produced each reply.

## API endpoints

| Method | Path | Purpose | Success status |
| --- | --- | --- | --- |
| GET | `/` | Serve the chat web interface | 200 |
| POST | `/chat` | Send a chat message and receive JSON | 200 |
| POST | `/chat/stream` | Stream an assistant reply progressively | 200 |
| POST | `/students` | Create a student | 201 |
| GET | `/students` | List students | 200 |
| GET | `/students/{student_id}` | Get a student | 200 |
| PUT | `/students/{student_id}` | Replace a student's details | 200 |
| DELETE | `/students/{student_id}` | Delete a student | 204 |
| POST | `/messages` | Store a chat message manually | 201 |
| GET | `/messages` | List stored messages | 200 |
| GET | `/messages/{message_id}` | Get a message | 200 |
| DELETE | `/messages/{message_id}` | Delete a message | 204 |
| GET | `/health` | Check API health | 200 |

Missing records return `404`, duplicate student emails return `400`, and empty or invalid payloads return `422`.

## Example requests and responses

### Normal chat request and response

Request:

```http
POST /chat
Content-Type: application/json
```

```json
{
  "session_id": "session_001",
  "message": "What is Python inheritance?"
}
```

Response (`200 OK`):

```json
{
  "session_id": "session_001",
  "reply": "Inheritance is an OOP concept where a child class reuses attributes and methods from a parent class...",
  "provider": "gemini"
}
```

### Streaming chat request and headers

Request:

```http
POST /chat/stream
Content-Type: application/json
```

```json
{
  "session_id": "session_001",
  "message": "Explain FastAPI in simple terms."
}
```

Response headers and body:

- `Content-Type: text/plain; charset=utf-8`
- `X-Chat-Provider`: `gemini` or `fallback`
- `X-Fallback-Reason` (present only when fallback is used): `missing_api_key`, `rate_limit`, `network_error`, or `provider_error`
- Body: UTF-8 plain text chunks streamed progressively as they arrive

### Student creation request and response

Request:

```http
POST /students
Content-Type: application/json
```

```json
{
  "name": "Ada Lovelace",
  "email": "ada@example.com",
  "department": "Computer Science"
}
```

Response (`201 Created`):

```json
{
  "id": 1,
  "name": "Ada Lovelace",
  "email": "ada@example.com",
  "department": "Computer Science"
}
```

## How streaming works

1. `POST /chat/stream` retrieves the latest 10 messages for `session_id`.
2. `ChatService.prepare_stream` opens Gemini's official async stream (`client.aio.models.generate_content_stream`) with the system instruction and conversation history, fetching the first chunk before sending response headers.
3. If `GEMINI_API_KEY` is missing or opening the Gemini stream fails, it switches to the streaming fallback before headers are sent so `X-Chat-Provider` accurately reports `fallback`.
4. The user message is saved to SQLite, and each chunk is yielded immediately via FastAPI `StreamingResponse` (`text/plain; charset=utf-8`).
5. The complete assistant reply is saved to SQLite only after the stream completes without client disconnect or mid-stream error.

## How conversation memory works

- Conversations are stored in the existing `messages` table (`id`, `session_id`, `role`, `sender`, `message`, `created_at`).
- Before calling Gemini, `ChatService.get_recent_history` queries SQLAlchemy for the latest 10 messages matching `Message.session_id == session_id` ordered newest-first, then reverses them into chronological order.
- Both user and assistant turns are included, isolated per `session_id`, and persisted across server restarts.

## How fallback works

`FallbackService` (`app/services/fallback_service.py`) provides deterministic, beginner-friendly answers for questions about Python, OOP/inheritance, FastAPI, Pydantic, SQLite/SQLAlchemy, and `/students` endpoints.

- If `GEMINI_API_KEY` is missing, Gemini is not called and the fallback responder handles both `/chat` and `/chat/stream`.
- If Gemini fails due to quota/rate limits (`429` / `RESOURCE_EXHAUSTED`), network errors, or other provider errors, the failure is classified and logged without exposing secrets, and the fallback responder replies while reporting `"provider": "fallback"` (JSON) or `X-Chat-Provider: fallback` (headers).

## Running tests

Tests run against isolated temporary SQLite databases and use mocked Gemini clients so no real API key or paid API calls are required.

```powershell
uv run pytest -v
```

Expected result: **34 passed**.
