"""
Custom LM Studio client using httpx.AsyncClient.
No OpenAI SDK — all communication via direct HTTP requests.
"""

import httpx
from config import (
    LM_STUDIO_CHAT_ENDPOINT,
    LM_STUDIO_MODEL,
    REQUEST_TIMEOUT,
    MAX_TOKENS,
    TEMPERATURE,
    SYSTEM_PROMPT,
)


class LMStudioClient:
    """
    Async client for communicating with LM Studio's local API.
    
    Uses httpx.AsyncClient to send POST requests to the
    /v1/chat/completions endpoint (OpenAI-compatible format).
    """

    def __init__(self) -> None:
        self._client: httpx.AsyncClient = httpx.AsyncClient(
            timeout=httpx.Timeout(REQUEST_TIMEOUT),
            headers={"Content-Type": "application/json"},
        )

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.aclose()

    async def generate(self, messages: list[dict[str, str]]) -> str:
        """
        Send a list of messages to LM Studio and return the assistant's response.

        Args:
            messages: List of message dicts with 'role' and 'content' keys.
                      Example: [{"role": "user", "content": "Hello"}]

        Returns:
            The assistant's response text.

        Raises:
            httpx.HTTPStatusError: If LM Studio returns a non-2xx status.
            httpx.ConnectError: If LM Studio is not running.
            KeyError: If the response format is unexpected.
        """
        payload: dict = {
            "model": LM_STUDIO_MODEL,
            "messages": messages,
            "max_tokens": MAX_TOKENS,
            "temperature": TEMPERATURE,
            "stream": False,
        }

        response: httpx.Response = await self._client.post(
            LM_STUDIO_CHAT_ENDPOINT,
            json=payload,
        )
        response.raise_for_status()

        data: dict = response.json()
        # Extract the assistant's message from the OpenAI-compatible response
        assistant_message: str = data["choices"][0]["message"]["content"]
        return assistant_message.strip()

    async def chat(
        self,
        message: str,
        history: list[dict[str, str]] | None = None,
    ) -> str:
        """
        High-level chat method that builds the full message list and calls generate().

        Args:
            message: The user's current message.
            history: Optional list of previous messages for context.

        Returns:
            The assistant's response text.
        """
        messages: list[dict[str, str]] = []

        # 1. System prompt
        messages.append({
            "role": "system",
            "content": SYSTEM_PROMPT,
        })

        # 2. Conversation history
        if history:
            messages.extend(history)

        # 3. Current user message
        messages.append({
            "role": "user",
            "content": message,
        })

        return await self.generate(messages)
