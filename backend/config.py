"""
Application configuration constants.
"""

# LM Studio Configuration
LM_STUDIO_BASE_URL: str = "http://localhost:1234"
LM_STUDIO_CHAT_ENDPOINT: str = f"{LM_STUDIO_BASE_URL}/v1/chat/completions"
LM_STUDIO_MODEL: str = "local-model"  # LM Studio auto-detects the loaded model

# Request Configuration
REQUEST_TIMEOUT: float = 120.0  # seconds — LLM responses can be slow
MAX_TOKENS: int = 2048
TEMPERATURE: float = 0.7

# Safety Configuration
DRY_RUN: bool = False  # When True, system tools log actions instead of executing

# CORS Configuration
CORS_ORIGINS: list[str] = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

# System Prompt
SYSTEM_PROMPT: str = """You are a helpful AI assistant with access to system tools.

You can perform the following actions when the user asks:
- Shut down the computer → respond with TOOL:shutdown_pc
- Put the computer to sleep → respond with TOOL:sleep_pc
- Restart the computer → respond with TOOL:restart_pc
- Open Google Chrome → respond with TOOL:open_chrome
- Open VS Code → respond with TOOL:open_vscode

IMPORTANT RULES:
1. When the user asks you to perform one of the above actions, respond ONLY with the corresponding TOOL: command on its own line, followed by a brief confirmation message.
2. For example, if the user says "shutdown my laptop", respond with:
   TOOL:shutdown_pc
   Shutting down the computer now.
3. For all other questions, respond normally as a helpful assistant.
4. Never execute arbitrary commands — only use the tools listed above.
5. If you're unsure whether to use a tool, ask the user for clarification.
"""
