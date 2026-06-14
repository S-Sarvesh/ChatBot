"""
Chat API route — handles incoming chat requests and returns AI responses.
"""

import logging
from fastapi import APIRouter, HTTPException

from models.chat_models import ChatRequest, ChatResponse
from services.lmstudio_client import LMStudioClient
from tools.tool_registry import detect_tool_call, execute_tool, strip_tool_tag

logger: logging.Logger = logging.getLogger(__name__)
router: APIRouter = APIRouter()

# Client instance — initialized via the app lifespan in main.py
lm_client: LMStudioClient | None = None


def get_client() -> LMStudioClient:
    """Get the LM Studio client instance, raising if not initialized."""
    if lm_client is None:
        raise HTTPException(
            status_code=503,
            detail="LM Studio client is not initialized. Server is starting up."
        )
    return lm_client


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Process a chat message:
    1. Send the message (with history) to LM Studio
    2. Check if the response contains a tool call
    3. If yes, execute the tool and include the result
    4. Return the response to the frontend
    """
    client: LMStudioClient = get_client()

    try:
        # Convert history to list of dicts for the LM Studio client
        history: list[dict[str, str]] = [
            {"role": msg.role, "content": msg.content}
            for msg in request.history
        ]

        # Get response from LM Studio
        raw_response: str = await client.chat(
            message=request.message,
            history=history,
        )
        logger.info(f"LM Studio response: {raw_response[:200]}...")

        # Check for tool calls
        tool_name: str | None = detect_tool_call(raw_response)

        if tool_name:
            # Execute the tool
            tool_result: str = execute_tool(tool_name)
            # Get the clean response message (without the TOOL tag)
            clean_response: str = strip_tool_tag(raw_response)
            # Combine the assistant message with the tool result
            final_response: str = f"{clean_response}\n\n🔧 *Tool executed: {tool_name}* — {tool_result}"

            return ChatResponse(
                response=final_response,
                tool_used=tool_name,
            )

        # No tool call — return the raw response
        return ChatResponse(response=raw_response)

    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)

        # Provide user-friendly error messages
        error_message: str = str(e)
        if "ConnectError" in type(e).__name__ or "connect" in error_message.lower():
            raise HTTPException(
                status_code=503,
                detail="Cannot connect to LM Studio. Make sure it is running at http://localhost:1234.",
            )
        elif "TimeoutException" in type(e).__name__ or "timeout" in error_message.lower():
            raise HTTPException(
                status_code=504,
                detail="LM Studio took too long to respond. Try a shorter message or check the model.",
            )
        else:
            raise HTTPException(
                status_code=500,
                detail=f"An error occurred while processing your message: {error_message}",
            )
