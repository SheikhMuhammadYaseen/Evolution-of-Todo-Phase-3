"""Structured JSON logging setup for agent service"""
import logging
import json
import sys
from datetime import datetime
from typing import Any, Dict, Optional


class JSONFormatter(logging.Formatter):
    """Custom formatter that outputs logs in JSON format"""

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON string.

        Args:
            record: LogRecord to format

        Returns:
            JSON-formatted log string
        """
        log_data: Dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Add extra fields if present
        if hasattr(record, "user_id"):
            log_data["user_id"] = record.user_id
        if hasattr(record, "duration"):
            log_data["duration_seconds"] = record.duration
        if hasattr(record, "status_code"):
            log_data["status_code"] = record.status_code
        if hasattr(record, "tool_name"):
            log_data["tool_name"] = record.tool_name
        if hasattr(record, "event"):
            log_data["event"] = record.event

        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """
    Set up structured JSON logger.

    Args:
        name: Logger name
        level: Logging level (default INFO)

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()

    # Create console handler with JSON formatter
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)

    return logger


def log_request(
    logger: logging.Logger,
    event: str,
    user_id: str,
    message: Optional[str] = None,
    **kwargs
) -> None:
    """
    Log request with structured data.

    Args:
        logger: Logger instance
        event: Event name (e.g., "chat_request", "tool_call")
        user_id: User ID
        message: Optional message content
        **kwargs: Additional fields to log
    """
    extra = {
        "event": event,
        "user_id": user_id,
        **kwargs
    }
    if message:
        extra["message"] = message[:100]  # Truncate long messages

    logger.info("", extra=extra)


def log_tool_call(
    logger: logging.Logger,
    tool_name: str,
    user_id: str,
    parameters: Dict[str, Any],
    duration: Optional[float] = None,
    success: bool = True,
    error: Optional[str] = None
) -> None:
    """
    Log tool call with parameters and result.

    Args:
        logger: Logger instance
        tool_name: Name of the tool being called
        user_id: User ID
        parameters: Tool parameters
        duration: Execution duration in seconds
        success: Whether call succeeded
        error: Error message if failed
    """
    extra = {
        "event": "tool_call",
        "tool_name": tool_name,
        "user_id": user_id,
        "parameters": json.dumps(parameters),
        "success": success
    }
    if duration is not None:
        extra["duration"] = duration
    if error:
        extra["error"] = error

    logger.info("Tool call", extra=extra)


def log_error(
    logger: logging.Logger,
    event: str,
    user_id: str,
    error: Exception,
    **kwargs
) -> None:
    """
    Log error with context.

    Args:
        logger: Logger instance
        event: Event name
        user_id: User ID
        error: Exception that occurred
        **kwargs: Additional context
    """
    extra = {
        "event": event,
        "user_id": user_id,
        "error": str(error),
        "error_type": type(error).__name__,
        **kwargs
    }

    logger.error("Error occurred", extra=extra, exc_info=True)


# Create default logger instance
default_logger = setup_logger("agent_service")
