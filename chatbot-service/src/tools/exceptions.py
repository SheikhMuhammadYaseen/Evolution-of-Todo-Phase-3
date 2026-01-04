"""Custom exception hierarchy for todo API interactions"""


class TodoAPIError(Exception):
    """Base exception for all todo API errors"""

    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class AuthenticationError(TodoAPIError):
    """Raised when authentication fails (401)"""

    def __init__(self, message: str = "Your session expired. Please refresh the page and sign in again."):
        super().__init__(message, status_code=401)


class ForbiddenError(TodoAPIError):
    """Raised when user lacks permission for the requested resource (403)"""

    def __init__(self, message: str = "You don't have permission to access this resource."):
        super().__init__(message, status_code=403)


class NotFoundError(TodoAPIError):
    """Raised when the requested resource is not found (404)"""

    def __init__(self, message: str, status_code: int = 404):
        super().__init__(message, status_code)


class TimeoutError(TodoAPIError):
    """Raised when request times out (408)"""

    def __init__(self, message: str = "Request timed out. Please try again."):
        super().__init__(message, status_code=408)


class ServiceUnavailableError(TodoAPIError):
    """Raised when the service is temporarily unavailable (503)"""

    def __init__(self, message: str = "Service is temporarily unavailable. Please try again in a moment."):
        super().__init__(message, status_code=503)


class NetworkError(TodoAPIError):
    """Raised when network connectivity issues occur"""

    def __init__(self, message: str = "Unable to reach the server. Please check your connection."):
        super().__init__(message, status_code=503)


class ValidationError(TodoAPIError):
    """Raised when input validation fails (400)"""

    def __init__(self, message: str):
        super().__init__(message, status_code=400)
