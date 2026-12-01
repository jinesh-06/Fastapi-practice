from fastapi import APIRouter

from models import ChatRequest, ChatResponse

router = APIRouter()

# Store conversations using session_id
chat_sessions = {}


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    session_id = request.session_id
    message = request.message

    # Create history if session is new
    if session_id not in chat_sessions:
        chat_sessions[session_id] = []

    history = chat_sessions[session_id]

    # Store user message
    history.append({
        "role": "user",
        "message": message
    })

    # Simple chatbot response
    reply = f"You said: {message}"

    # Store bot response
    history.append({
        "role": "assistant",
        "message": reply
    })

    return ChatResponse(
        reply=reply,
        history=history
    )


@router.get("/history/{session_id}")
def get_history(session_id: str):

    if session_id not in chat_sessions:
        return {
            "session_id": session_id,
            "history": []
        }

    return {
        "session_id": session_id,
        "history": chat_sessions[session_id]
    }


@router.delete("/history/{session_id}")
def delete_history(session_id: str):

    if session_id not in chat_sessions:
        return {
            "message": "Session not found"
        }

    del chat_sessions[session_id]

    return {
        "message": "Chat history deleted successfully",
        "session_id": session_id
    }