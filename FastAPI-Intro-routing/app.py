
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
from bot import get_bot_reply

app = FastAPI(title="Day 5 Student and Chat API")

df = pd.read_csv("students.csv")

@app.get("/")
def home():
    return {"message": "Hello World "}

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "message": "API is running"
    }

@app.get("/students/{id}")
def get_student(id: int):
    result = df[df["id"] == id]

    if result.empty:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return result.to_dict(orient="records")[0]


@app.get("/students")
def get_students(dept: str | None = None):
    if dept:
        result = df[df["dept"].str.upper() == dept.upper()]
    else:
        result = df

    return result.to_dict(orient="records")


class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
def chat(request: ChatRequest):
    reply = get_bot_reply(request.message)

    return {
        "user_message": request.message,
        "bot_reply": reply
    }
