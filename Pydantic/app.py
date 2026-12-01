from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers.chat import router as chat_router
from routers.students import router as students_router

app = FastAPI(
    title="Student API",
    description="Student management and chatbot API",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(chat_router)
app.include_router(students_router)


@app.get("/")
def home():
    return {
        "message": "FastAPI application is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }