"""FastAPI agent service with chat endpoints"""
import logging
import json
import time
import os
import asyncio
from datetime import datetime
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

# Load environment variables from .env file
# Get the project root (parent of src directory)
_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_current_dir)
_env_path = os.path.join(_project_root, '.env')
load_dotenv(_env_path)

from .config import get_settings
from .tools.auth_context import set_auth_context, clear_auth_context
from .tools.exceptions import (
    TodoAPIError,
    AuthenticationError,
    NotFoundError,
    ForbiddenError,
    TimeoutError as TodoTimeoutError,
    ServiceUnavailableError,
    NetworkError
)
from .tools.logger import setup_logger, log_request, log_error
from .agent.orchestrator import process_user_message
from openai import RateLimitError


# Configure structured JSON logging
logger = setup_logger("chatbot_service", level=logging.INFO)

# Load settings
settings = get_settings()

# Initialize FastAPI app
app = FastAPI(
    title="Phase III AI-Powered Todo Chatbot - Chatbot Service",
    version="0.1.0"
)

# CORS middleware for frontend origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests with timing and context"""
    start_time = time.time()

    # Extract user_id from headers if present
    user_id = request.headers.get("X-User-ID", "unknown")

    # Log request
    log_request(
        logger,
        event="http_request",
        user_id=user_id,
        method=request.method,
        path=request.url.path,
        query_params=str(request.query_params)
    )

    # Process request
    try:
        response = await call_next(request)
        duration = time.time() - start_time

        # Log response
        log_request(
            logger,
            event="http_response",
            user_id=user_id,
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration=duration
        )

        return response
    except Exception as e:
        duration = time.time() - start_time
        log_error(
            logger,
            event="http_error",
            user_id=user_id,
            error=e,
            method=request.method,
            path=request.url.path,
            duration=duration
        )
        raise


# Request/Response models
class ChatMessageRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatMessageResponse(BaseModel):
    response: str
    conversation_id: str


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint for service monitoring"""
    return {
        "status": "healthy",
        "service": "chatbot-service",
        "version": "0.1.0"
    }


# Retry logic with exponential backoff for rate limiting
async def call_agent_with_retry(message: str, user_id: str, conversation_id: Optional[str]):
    """Call agent with retry logic"""
    max_retries = 3
    for attempt in range(max_retries):
        try:
            return await process_user_message(message, user_id, conversation_id)
        except RateLimitError as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff: 1, 2, 4 seconds
                logger.warning(json.dumps({
                    "event": "rate_limit_retry",
                    "timestamp": datetime.now().isoformat(),
                    "user_id": user_id,
                    "attempt": attempt + 1,
                    "wait_time": wait_time
                }))
                await asyncio.sleep(wait_time)
                continue
            raise


@app.post("/chat/message", response_model=ChatMessageResponse)
async def process_chat_message(
    request: ChatMessageRequest,
    x_user_id: str = Header(..., alias="X-User-ID"),
    x_jwt_token: str = Header(..., alias="X-JWT-Token")
):
    """
    Process chat message through AI agent with authentication context.

    Headers:
        X-User-ID: User ID from authenticated session
        X-JWT-Token: JWT access token for Phase II API calls

    Body:
        message: User's natural language message
        conversation_id: Optional conversation tracking ID

    Returns:
        Agent response with conversation ID
    """
    start_time = datetime.now()

    # Validate authentication context
    if not x_jwt_token or not x_user_id:
        logger.error(json.dumps({
            "event": "auth_missing",
            "timestamp": start_time.isoformat(),
            "error": "Missing authentication headers"
        }))
        raise HTTPException(status_code=401, detail="Missing authentication")

    # Set authentication context for this request (thread-safe)
    set_auth_context(x_jwt_token, x_user_id)

    try:
        # Log request
        logger.info(json.dumps({
            "event": "chat_request",
            "timestamp": start_time.isoformat(),
            "user_id": x_user_id,
            "message": request.message[:100],  # Truncate long messages in logs
            "conversation_id": request.conversation_id
        }))

        # Process message with agent (with retry logic)
        result = await call_agent_with_retry(
            request.message,
            x_user_id,
            request.conversation_id
        )

        # Log success
        duration = (datetime.now() - start_time).total_seconds()
        logger.info(json.dumps({
            "event": "chat_success",
            "timestamp": datetime.now().isoformat(),
            "user_id": x_user_id,
            "duration_seconds": duration,
            "response_length": len(result["response"])
        }))

        return ChatMessageResponse(
            response=result["response"],
            conversation_id=result["conversation_id"]
        )

    except AuthenticationError as e:
        logger.error(json.dumps({
            "event": "auth_error",
            "timestamp": datetime.now().isoformat(),
            "user_id": x_user_id,
            "error": str(e)
        }))
        raise HTTPException(status_code=401, detail="Session expired. Please refresh the page and sign in again.")

    except NotFoundError as e:
        logger.warning(json.dumps({
            "event": "not_found",
            "timestamp": datetime.now().isoformat(),
            "user_id": x_user_id,
            "error": str(e)
        }))
        # Don't raise 404, let agent handle it conversationally
        return ChatMessageResponse(
            response="I couldn't find that item. Could you please clarify?",
            conversation_id=request.conversation_id or x_user_id
        )

    except ForbiddenError as e:
        logger.error(json.dumps({
            "event": "forbidden",
            "timestamp": datetime.now().isoformat(),
            "user_id": x_user_id,
            "error": str(e)
        }))
        raise HTTPException(status_code=403, detail="You don't have permission for that operation.")

    except TodoTimeoutError as e:
        logger.warning(json.dumps({
            "event": "timeout",
            "timestamp": datetime.now().isoformat(),
            "user_id": x_user_id,
            "error": str(e)
        }))
        raise HTTPException(status_code=408, detail="Request timed out. Please try again.")

    except (NetworkError, ServiceUnavailableError) as e:
        logger.error(json.dumps({
            "event": "service_unavailable",
            "timestamp": datetime.now().isoformat(),
            "user_id": x_user_id,
            "error": str(e)
        }))
        raise HTTPException(status_code=503, detail="Service is temporarily unavailable. Please try again in a moment.")

    except RateLimitError as e:
        logger.error(json.dumps({
            "event": "rate_limit",
            "timestamp": datetime.now().isoformat(),
            "user_id": x_user_id,
            "error": "Rate limit exceeded"
        }))
        raise HTTPException(
            status_code=429,
            detail="I'm experiencing high demand right now. Please try again in a moment."
        )

    except TodoAPIError as e:
        logger.error(json.dumps({
            "event": "api_error",
            "timestamp": datetime.now().isoformat(),
            "user_id": x_user_id,
            "error": str(e),
            "status_code": e.status_code
        }))
        raise HTTPException(
            status_code=e.status_code or 500,
            detail=e.message
        )

    except Exception as e:
        # Log full error server-side
        import traceback
        traceback.print_exc()
        logger.error(json.dumps({
            "event": "unexpected_error",
            "timestamp": datetime.now().isoformat(),
            "user_id": x_user_id,
            "error": str(e),
            "type": type(e).__name__
        }), exc_info=True)

        # Return user-friendly message
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Please try again."
        )

    finally:
        # Clear authentication context after request (prevents leaks)
        clear_auth_context()


# Run with: uvicorn src.server:app --reload --port 8001
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.chatbot_service_port)
