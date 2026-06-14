"""
Tool registry — maps tool names to their functions.
Handles detection and safe execution of tool calls from model responses.
"""

import re
import logging
from typing import Callable

from tools.system_tools import (
    shutdown_pc,
    sleep_pc,
    restart_pc,
    open_chrome,
    open_vscode,
)

logger: logging.Logger = logging.getLogger(__name__)

# Registry mapping tool names to their callable functions
TOOLS: dict[str, Callable[[], str]] = {
    "shutdown_pc": shutdown_pc,
    "sleep_pc": sleep_pc,
    "restart_pc": restart_pc,
    "open_chrome": open_chrome,
    "open_vscode": open_vscode,
}

# Human-readable descriptions for each tool
TOOL_DESCRIPTIONS: dict[str, str] = {
    "shutdown_pc": "Shut down the computer",
    "sleep_pc": "Put the computer to sleep",
    "restart_pc": "Restart the computer",
    "open_chrome": "Open Google Chrome browser",
    "open_vscode": "Open Visual Studio Code editor",
}

# Pattern to detect tool calls in model output: TOOL:<tool_name>
_TOOL_PATTERN: re.Pattern[str] = re.compile(r"TOOL:(\w+)", re.IGNORECASE)


def detect_tool_call(response: str) -> str | None:
    """
    Parse the model's response to detect a tool call.

    Looks for the pattern `TOOL:<tool_name>` in the response text.
    Only returns tool names that exist in the registry.

    Args:
        response: The raw text response from the LLM.

    Returns:
        The tool name if a valid tool call was detected, None otherwise.
    """
    match: re.Match[str] | None = _TOOL_PATTERN.search(response)
    if match:
        tool_name: str = match.group(1).lower()
        if tool_name in TOOLS:
            logger.info(f"Detected tool call: {tool_name}")
            return tool_name
        else:
            logger.warning(f"Unknown tool referenced: {tool_name}")
    return None


def execute_tool(tool_name: str) -> str:
    """
    Execute a tool by name from the registry.

    Args:
        tool_name: The name of the tool to execute (must exist in TOOLS).

    Returns:
        The result message from the tool execution.

    Raises:
        ValueError: If the tool name is not registered.
    """
    if tool_name not in TOOLS:
        raise ValueError(f"Tool '{tool_name}' is not registered.")

    logger.info(f"Executing tool: {tool_name}")
    result: str = TOOLS[tool_name]()
    logger.info(f"Tool result: {result}")
    return result


def strip_tool_tag(response: str) -> str:
    """
    Remove the TOOL:<name> tag from the response, returning the clean message.

    Args:
        response: The raw model response possibly containing a TOOL tag.

    Returns:
        The response text with the TOOL tag removed and whitespace cleaned.
    """
    cleaned: str = _TOOL_PATTERN.sub("", response).strip()
    return cleaned if cleaned else "Done."
