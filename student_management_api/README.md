# Student Management API

A small, beginner-friendly REST API for managing student records and storing chat messages. The API uses FastAPI, SQLAlchemy, Pydantic, and SQLite.

## Technologies

- Python 3.11+
- FastAPI and Uvicorn
- SQLite and SQLAlchemy 2
- Pydantic v2
- Pytest, HTTPX, and FastAPI TestClient
- uv

## Project structure

```text
student_management_api/
├── app/
│   ├── routers/
│   │   ├── messages.py
│   │   └── students.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── tests/
│   ├── conftest.py
│   ├── test_messages.py
│   └── test_students.py
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Install and run

Install Python 3.11 or newer and [uv](https://docs.astral.sh/uv/). From this project directory, install the application and test dependencies:

```powershell
uv sync --all-groups
```

Start the development server:

```powershell
uv run uvicorn app.main:app --reload
```

The local SQLite database `student_management.db` is created in the project directory when the application starts.

## API documentation

- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>
- Health check: <http://127.0.0.1:8000/health>

The health endpoint responds with `{"status":"healthy"}`.

## Endpoints

| Method | Path | Purpose | Success status |
| --- | --- | --- | --- |
| POST | `/students` | Create a student | 201 |
| GET | `/students` | List students | 200 |
| GET | `/students/{student_id}` | Get a student | 200 |
| PUT | `/students/{student_id}` | Replace a student's details | 200 |
| DELETE | `/students/{student_id}` | Delete a student | 204 |
| POST | `/messages` | Store a chat message | 201 |
| GET | `/messages` | List chat messages | 200 |
| GET | `/messages/{message_id}` | Get a chat message | 200 |
| DELETE | `/messages/{message_id}` | Delete a chat message | 204 |
| GET | `/health` | Check API health | 200 |

Missing records return 404. Student email conflicts return 400, and invalid request bodies return 422.

### Example requests and responses

Create a student:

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

Example response (`201 Created`):

```json
{
  "id": 1,
  "name": "Ada Lovelace",
  "email": "ada@example.com",
  "department": "Computer Science"
}
```

Create a message:

```http
POST /messages
Content-Type: application/json
```

```json
{
  "sender": "Ada",
  "message": "Hello, everyone!"
}
```

Example response (`201 Created`):

```json
{
  "id": 1,
  "sender": "Ada",
  "message": "Hello, everyone!",
  "created_at": "2025-01-01T12:00:00"
}
```

## Database tables

- `students`: auto-incrementing `id`, required `name`, unique required `email`, and required `department`.
- `messages`: auto-incrementing `id`, required `sender`, required message `Text`, and automatically generated `created_at`.

## Tests

Each test gets its own SQLite database under pytest's temporary directory. The test fixture overrides the production `get_db` dependency, so tests never write to the development database.

Run all tests:

```powershell
uv run pytest
```

Expected result: **15 passed**.