"""Pydantic request and response schemas."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class StudentBase(BaseModel):
    """Fields shared by student create and update requests."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    department: str = Field(min_length=1, max_length=100)


class StudentCreate(StudentBase):
    """Request body for creating a student."""


class StudentUpdate(StudentBase):
    """Request body for replacing a student's details."""


class StudentResponse(StudentBase):
    """Student data returned by the API."""

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    id: int


class MessageCreate(BaseModel):
    """Request body for creating a chat message."""

    model_config = ConfigDict(str_strip_whitespace=True)

    sender: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1)
    session_id: str | None = Field(default=None, min_length=1, max_length=100)
    role: Literal["user", "assistant"] | None = None


class MessageResponse(MessageCreate):
    """Message data returned by the API."""

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    id: int
    created_at: datetime


class ChatRequest(BaseModel):
    """Request body for chat and streaming chat endpoints."""

    model_config = ConfigDict(str_strip_whitespace=True)

    session_id: str = Field(
        min_length=1,
        max_length=100,
        examples=["session_001"],
    )
    message: str = Field(
        min_length=1,
        max_length=10000,
        examples=["What is Python inheritance?"],
    )


class ChatResponse(BaseModel):
    """Response body returned by POST /chat."""

    session_id: str
    reply: str
    provider: Literal["gemini", "fallback"]
