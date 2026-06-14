"""
System tool functions for the AI assistant.

Each tool performs a specific system action (shutdown, sleep, restart, etc.).
All tools respect the DRY_RUN configuration flag for safety.
"""

import subprocess
import logging
from config import DRY_RUN

logger: logging.Logger = logging.getLogger(__name__)


def _run_command(command: str, tool_name: str) -> str:
    """
    Execute a system command safely.

    Args:
        command: The shell command to execute.
        tool_name: Human-readable name of the tool (for logging).

    Returns:
        A success or dry-run message.
    """
    if DRY_RUN:
        logger.info(f"[DRY RUN] {tool_name}: would execute '{command}'")
        return f"[DRY RUN] {tool_name} — command logged but not executed."

    try:
        subprocess.Popen(
            command,
            shell=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        logger.info(f"[EXECUTED] {tool_name}: '{command}'")
        return f"{tool_name} executed successfully."
    except Exception as e:
        logger.error(f"[ERROR] {tool_name}: {e}")
        return f"Failed to execute {tool_name}: {str(e)}"


def shutdown_pc() -> str:
    """Shut down the computer."""
    return _run_command("shutdown /s /t 5", "Shutdown PC")


def sleep_pc() -> str:
    """Put the computer to sleep."""
    return _run_command(
        "rundll32.exe powrprof.dll,SetSuspendState 0,1,0",
        "Sleep PC"
    )


def restart_pc() -> str:
    """Restart the computer."""
    return _run_command("shutdown /r /t 5", "Restart PC")


def open_chrome() -> str:
    """Open Google Chrome browser."""
    return _run_command("start chrome", "Open Chrome")


def open_vscode() -> str:
    """Open Visual Studio Code."""
    return _run_command("code", "Open VS Code")
