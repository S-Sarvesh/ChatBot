"""
Pydantic models for chat request/response validation.
"""

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """A single message in the conversation history."""
    role: str = Field(..., description="The role of the message sender: 'user' or 'assistant'")
    content: str = Field(..., description="The text content of the message")


class ChatRequest(BaseModel):
    """Incoming chat request from the frontend."""
    message: str = Field(..., min_length=1, description="The user's message")
    history: list[ChatMessage] = Field(
        default_factory=list,
        description="Previous conversation messages for context"
    )


class ChatResponse(BaseModel):
    """Outgoing chat response to the frontend."""
    response: str = Field(..., description="The assistant's response text")
    tool_used: str | None = Field(
        default=None,
        description="Name of the tool that was executed, if any"
    )
