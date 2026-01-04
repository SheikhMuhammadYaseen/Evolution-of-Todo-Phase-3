"""Thread-safe authentication context using ContextVar for request-scoped storage"""
from contextvars import ContextVar
from typing import Optional


# Request-scoped context variables (thread-safe)
jwt_token_context: ContextVar[str] = ContextVar('jwt_token', default='')
user_id_context: ContextVar[str] = ContextVar('user_id', default='')


def set_auth_context(token: str, user_id: str) -> None:
    """
    Set authentication context for current request scope.

    Args:
        token: JWT access token from frontend session
        user_id: User ID from authenticated session
    """
    jwt_token_context.set(token)
    user_id_context.set(user_id)


def get_jwt_token() -> str:
    """Get JWT token from current request context"""
    return jwt_token_context.get()


def get_user_id() -> str:
    """Get user ID from current request context"""
    return user_id_context.get()


def clear_auth_context() -> None:
    """Clear authentication context after request completion"""
    jwt_token_context.set('')
    user_id_context.set('')
