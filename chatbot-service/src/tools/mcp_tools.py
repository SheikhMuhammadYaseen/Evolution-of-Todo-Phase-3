"""MCP tool definitions wrapping Phase II REST API endpoints"""
import os
import time
import httpx
from typing import Optional, Dict, Any, List
from functools import wraps
from mcp.server.fastmcp import FastMCP
from .auth_context import get_jwt_token, get_user_id
from .exceptions import (
    TodoAPIError,
    AuthenticationError,
    NotFoundError,
    ForbiddenError,
    TimeoutError,
    ServiceUnavailableError,
    NetworkError,
    ValidationError
)
from .logger import setup_logger, log_tool_call
# Set up logger for MCP tools
tool_logger = setup_logger("mcp_tools")
# Event hook to inject JWT Authorization header
async def add_auth_header(request: httpx.Request) -> None:
    """
    Inject JWT token into Authorization header for Phase II API calls.
    This event hook is called before each HTTP request.
    """
    token = get_jwt_token()
    if token:
        request.headers["Authorization"] = f"Bearer {token}"
        request.headers["User-Agent"] = "Phase3-AI-Chatbot-Agent/1.0"
# Create HTTP client with auth injection and connection pooling
api_client = httpx.AsyncClient(
    base_url=os.getenv("PHASE2_API_URL", "http://localhost:8000"),
    timeout=30.0,
    event_hooks={"request": [add_auth_header]},
    limits=httpx.Limits(max_keepalive_connections=20, max_connections=100)
)
# Initialize MCP server
mcp = FastMCP("phase2-todo-api")
def log_tool_execution(tool_name: str):
    """
    Decorator to log tool execution with timing and parameters.
    Args:
        tool_name: Name of the tool being decorated
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            user_id = get_user_id()
            start_time = time.time()
            try:
                # Log tool call start
                tool_logger.info(f"Tool call started: {tool_name}", extra={
                    "event": "tool_call_start",
                    "tool_name": tool_name,
                    "user_id": user_id,
                    "parameters": str(kwargs)
                })
                # Execute tool
                result = await func(*args, **kwargs)
                duration = time.time() - start_time
                # Log success
                log_tool_call(
                    tool_logger,
                    tool_name=tool_name,
                    user_id=user_id,
                    parameters=kwargs,
                    duration=duration,
                    success=True
                )
                return result
            except Exception as e:
                duration = time.time() - start_time
                # Log failure
                log_tool_call(
                    tool_logger,
                    tool_name=tool_name,
                    user_id=user_id,
                    parameters=kwargs,
                    duration=duration,
                    success=False,
                    error=str(e)
                )
                raise
        return wrapper
    return decorator
@mcp.tool()
@log_tool_execution("create_task")
async def create_task(title: str, description: str = "", due_date: Optional[str] = None) -> Dict[str, Any]:
    """
    Create a new todo task in the Phase II backend.
    Args:
        title: Task title (required, non-empty)
        description: Task description (optional)
        due_date: ISO format date string (optional)
    Returns:
        Created task object with id, title, description, status
    """
    user_id = get_user_id()
    # Input validation
    if not title or not title.strip():
        raise ValidationError("Task title cannot be empty")
    # Truncate long titles (> 200 chars) and move excess to description
    if len(title) > 200:
        truncated_title = title[:200].strip()
        overflow = title[200:].strip()
        description = f"{overflow}\n{description}".strip() if description else overflow
        title = truncated_title
    try:
        response = await api_client.post(
            "/api/tasks",
            json={
                "title": title,
                "description": description,
                "due_date": due_date
            }
        )
        if response.status_code == 201:
            return response.json()
        elif response.status_code == 401:
            raise AuthenticationError()
        elif response.status_code == 403:
            raise ForbiddenError()
        elif response.status_code == 503:
            raise ServiceUnavailableError()
        else:
            response.raise_for_status()
            return response.json()
    except httpx.TimeoutException:
        raise TimeoutError()
    except httpx.NetworkError:
        raise NetworkError()
    except (AuthenticationError, ForbiddenError, ServiceUnavailableError, TimeoutError, NetworkError, ValidationError):
        # Re-raise our custom exceptions
        raise
    except Exception as e:
        raise TodoAPIError(f"Unexpected error creating task: {str(e)}")
@mcp.tool()
@log_tool_execution("list_tasks")
async def list_tasks(
    status: Optional[str] = None,
    limit: int = 100,
    due_date_filter: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    List user's todo tasks with optional filtering.
    Args:
        status: Filter by status ("complete", "incomplete", or None for all)
        limit: Maximum number of tasks to return (default 100)
        due_date_filter: Filter by due date (ISO format, optional)
    Returns:
        List of task objects
    """
    user_id = get_user_id()
    params = {"limit": limit}
    if status:
        params["status"] = status
    if due_date_filter:
        params["due_date"] = due_date_filter
    try:
        response = await api_client.get("/api/tasks", params=params)
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 401:
            raise AuthenticationError()
        elif response.status_code == 403:
            raise ForbiddenError()
        elif response.status_code == 503:
            raise ServiceUnavailableError()
        else:
            response.raise_for_status()
            return response.json()
    except httpx.TimeoutException:
        raise TimeoutError()
    except httpx.NetworkError:
        raise NetworkError()
    except (AuthenticationError, ForbiddenError, ServiceUnavailableError, TimeoutError, NetworkError):
        raise
    except Exception as e:
        raise TodoAPIError(f"Unexpected error listing tasks: {str(e)}")

@mcp.tool()
@log_tool_execution("mark_task_complete")
async def mark_task_complete(
    task_identifier: str | int,
    new_status: str
) -> Dict[str, Any]:
    """
    Mark a task as complete or incomplete.
    Args:
        task_identifier: Task title or ID to identify which task
        new_status: "complete" or "incomplete"
    Returns:
        Updated task object with new status
    """
    user_id = get_user_id()
    try:
        # First, find the task by title or ID
        # If task_identifier is numeric, use it as ID directly
        if isinstance(task_identifier, int):
            task_id = task_identifier
        else:
            # Search for task by title
            tasks_response = await api_client.get("/api/tasks")
            if tasks_response.status_code != 200:
                raise TodoAPIError("Failed to fetch tasks for matching", tasks_response.status_code)
            tasks = tasks_response.json()
            matching_tasks = [
                task for task in tasks
                if task_identifier.lower() in task.get('title', '').lower()
            ]
            if len(matching_tasks) == 0:
                raise NotFoundError(f"No task found matching '{task_identifier}'", 404)
            elif len(matching_tasks) > 1:
                # Multiple matches - return helpful message
                task_list = "\n".join([f"- {task['title']} (ID: {task['id']})" for task in matching_tasks])
                raise TodoAPIError(
                    f"Multiple tasks match '{task_identifier}'. Please be more specific:\n{task_list}",
                    400
                )
            task_id = matching_tasks[0]['id']
        # Mark complete/incomplete via Phase II API
        response = await api_client.patch(f"/api/tasks/{task_id}/complete")
        if response.status_code == 200:
            updated_task = response.json()
            return updated_task
        elif response.status_code == 404:
            raise NotFoundError(f"Task {task_id} not found")
        elif response.status_code == 401:
            raise AuthenticationError()
        elif response.status_code == 403:
            raise ForbiddenError("You don't have permission to modify this task")
        elif response.status_code == 503:
            raise ServiceUnavailableError()
        else:
            response.raise_for_status()
            return response.json()
    except httpx.TimeoutException:
        raise TimeoutError()
    except httpx.NetworkError:
        raise NetworkError()
    except (AuthenticationError, ForbiddenError, NotFoundError, ServiceUnavailableError, TimeoutError, NetworkError, TodoAPIError):
        raise
    except Exception as e:
        raise TodoAPIError(f"Unexpected error marking task complete: {str(e)}")
@mcp.tool()
@log_tool_execution("update_task")
async def update_task(
    task_identifier: str | int,
    new_title: str | None = None,
    new_description: str | None = None,
    new_due_date: str | None = None
) -> Dict[str, Any]:
    """
    Update an existing task's details (title, due date, description).
    Args:
        task_identifier: Task title or ID to identify which task
        new_title: New task title (optional)
        new_due_date: New due date in ISO format (optional)
        new_description: New task description (optional)
    Returns:
        Updated task object
    """
    user_id = get_user_id()
    try:
        # First, find the task by title or ID (reuse logic from mark_task_complete)
        if isinstance(task_identifier, int):
            task_id = task_identifier
        else:
            # Search for task by title
            tasks_response = await api_client.get("/api/tasks")
            if tasks_response.status_code != 200:
                raise TodoAPIError("Failed to fetch tasks for matching", tasks_response.status_code)
            tasks = tasks_response.json()
            matching_tasks = [
                task for task in tasks
                if task_identifier.lower() in task.get('title', '').lower()
            ]
            if len(matching_tasks) == 0:
                raise NotFoundError(f"No task found matching '{task_identifier}'", 404)
            elif len(matching_tasks) > 1:
                # Multiple matches - return helpful message
                task_list = "\n".join([f"- {task['title']} (ID: {task['id']})" for task in matching_tasks])
                raise TodoAPIError(
                    f"Multiple tasks match '{task_identifier}'. Please be more specific:\n{task_list}",
                    400
                )
            task_id = matching_tasks[0]['id']
        # Build update payload with only provided fields
        update_data = {}
        if new_title is not None:
            update_data["title"] = new_title
        if new_due_date is not None:
            update_data["due_date"] = new_due_date
        if new_description is not None:
            update_data["description"] = new_description
        # If no updates provided, return error
        if not update_data:
            raise TodoAPIError("No updates provided. Please specify what to change (title, due date, or description).", 400)
        # Update task via Phase II API
        response = await api_client.put(
            f"/api/tasks/{task_id}",
            json=update_data
        )
        if response.status_code == 200:
            updated_task = response.json()
            return updated_task
        elif response.status_code == 404:
            raise NotFoundError(f"Task {task_id} not found")
        elif response.status_code == 401:
            raise AuthenticationError()
        elif response.status_code == 403:
            raise ForbiddenError("You don't have permission to modify this task")
        elif response.status_code == 503:
            raise ServiceUnavailableError()
        else:
            response.raise_for_status()
            return response.json()
    except httpx.TimeoutException:
        raise TimeoutError()
    except httpx.NetworkError:
        raise NetworkError()
    except (AuthenticationError, ForbiddenError, NotFoundError, ServiceUnavailableError, TimeoutError, NetworkError, TodoAPIError):
        raise
    except Exception as e:
        raise TodoAPIError(f"Unexpected error updating task: {str(e)}")
@mcp.tool()
@log_tool_execution("delete_task")
async def delete_task(
    task_identifier: str | int
) -> str:
    """
    Delete a task by ID or title.
    WARNING: This tool should only be called after user confirmation.
    Args:
        task_identifier: Task title or ID to identify which task to delete
    Returns:
        Confirmation message
    """
    user_id = get_user_id()
    try:
        # Find the task by title or ID (same matching logic)
        if isinstance(task_identifier, int):
            task_id = task_identifier
        else:
            # Search for task by title
            tasks_response = await api_client.get("/api/tasks")
            if tasks_response.status_code != 200:
                raise TodoAPIError("Failed to fetch tasks for matching", tasks_response.status_code)
            tasks = tasks_response.json()
            matching_tasks = [
                task for task in tasks
                if task_identifier.lower() in task.get('title', '').lower()
            ]
            if len(matching_tasks) == 0:
                raise NotFoundError(f"No task found matching '{task_identifier}'", 404)
            elif len(matching_tasks) > 1:
                # Multiple matches - return helpful message
                task_list = "\n".join([f"- {task['title']} (ID: {task['id']})" for task in matching_tasks])
                raise TodoAPIError(
                    f"Multiple tasks match '{task_identifier}'. Please be more specific:\n{task_list}",
                    400
                )
            task_id = matching_tasks[0]['id']
        # Delete task via Phase II API
        response = await api_client.delete(f"/api/tasks/{task_id}")
        if response.status_code == 204 or response.status_code == 200:
            return f"Successfully deleted task {task_id}"
        elif response.status_code == 404:
            raise NotFoundError(f"Task {task_id} not found")
        elif response.status_code == 401:
            raise AuthenticationError()
        elif response.status_code == 403:
            raise ForbiddenError("You don't have permission to delete this task")
        elif response.status_code == 503:
            raise ServiceUnavailableError()
        else:
            response.raise_for_status()
            return f"Deleted task {task_id}"
    except httpx.TimeoutException:
        raise TimeoutError()
    except httpx.NetworkError:
        raise NetworkError()
    except (AuthenticationError, ForbiddenError, NotFoundError, ServiceUnavailableError, TimeoutError, NetworkError, TodoAPIError):
        raise
    except Exception as e:
        raise TodoAPIError(f"Unexpected error deleting task: {str(e)}")
@mcp.tool()
@log_tool_execution("get_overdue_tasks")
async def get_overdue_tasks() -> List[Dict[str, Any]]:
    """
    Get all overdue tasks (due_date < today and status = incomplete).
    Returns:
        List of overdue task objects
    """
    user_id = get_user_id()
    try:
        # Get all incomplete tasks
        response = await api_client.get(
            "/api/tasks",
            params={"status": "incomplete"}
        )
        if response.status_code != 200:
            response.raise_for_status()
        tasks = response.json()
        # Filter for overdue (due_date < today)
        from datetime import date
        today = date.today()
        overdue_tasks = []
        for task in tasks:
            if task.get('due_date'):
                try:
                    due_date = date.fromisoformat(task['due_date'].split('T')[0])
                    if due_date < today:
                        overdue_tasks.append(task)
                except (ValueError, AttributeError):
                    # Skip tasks with invalid dates
                    continue
        return overdue_tasks
    except httpx.TimeoutException:
        raise TimeoutError()
    except httpx.NetworkError:
        raise NetworkError()
    except (AuthenticationError, ForbiddenError, ServiceUnavailableError, TimeoutError, NetworkError):
        raise
    except Exception as e:
        raise TodoAPIError(f"Unexpected error getting overdue tasks: {str(e)}")

@mcp.tool()
@log_tool_execution("get_task_summary")
async def get_task_summary() -> Dict[str, Any]:
    """
    Get summary statistics about user's tasks.
    Returns:
        Dict with counts: total, completed, pending, overdue
    """
    user_id = get_user_id()
    try:
        # Get all tasks
        response = await api_client.get("/api/tasks")
        if response.status_code != 200:
            response.raise_for_status()
        tasks = response.json()
        total = len(tasks)
        completed = sum(1 for task in tasks if task.get('status') in [True, 'complete'])
        pending = total - completed
        # Count overdue
        from datetime import date
        today = date.today()
        overdue = 0
        for task in tasks:
            if task.get('status') in [False, 'incomplete'] and task.get('due_date'):
                try:
                    due_date = date.fromisoformat(task['due_date'].split('T')[0])
                    if due_date < today:
                        overdue += 1
                except (ValueError, AttributeError):
                    continue
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "overdue": overdue
        }
    except httpx.TimeoutException:
        raise TimeoutError()
    except httpx.NetworkError:
        raise NetworkError()
    except (AuthenticationError, ForbiddenError, ServiceUnavailableError, TimeoutError, NetworkError):
        raise
    except Exception as e:
        raise TodoAPIError(f"Unexpected error getting task summary: {str(e)}")
@mcp.tool()
@log_tool_execution("get_tasks_by_week")
async def get_tasks_by_week() -> Dict[str, List[Dict[str, Any]]]:
    """
    Get tasks due within the current week, grouped by day.
    Returns:
        Dict with days as keys and lists of tasks as values
    """
    user_id = get_user_id()
    try:
        # Get all incomplete tasks
        response = await api_client.get(
            "/api/tasks",
            params={"status": "incomplete"}
        )
        if response.status_code != 200:
            response.raise_for_status()
        tasks = response.json()
        # Filter for tasks due this week
        from datetime import date, timedelta
        today = date.today()
        week_start = today - timedelta(days=today.weekday())  # Monday
        week_end = week_start + timedelta(days=6)  # Sunday
        tasks_by_day = {}
        for task in tasks:
            if task.get('due_date'):
                try:
                    due_date = date.fromisoformat(task['due_date'].split('T')[0])
                    if week_start <= due_date <= week_end:
                        day_name = due_date.strftime('%A')  # Monday, Tuesday, etc.
                        if day_name not in tasks_by_day:
                            tasks_by_day[day_name] = []
                        tasks_by_day[day_name].append(task)
                except (ValueError, AttributeError):
                    continue
        return tasks_by_day
    except httpx.TimeoutException:
        raise TimeoutError()
    except httpx.NetworkError:
        raise NetworkError()
    except (AuthenticationError, ForbiddenError, ServiceUnavailableError, TimeoutError, NetworkError):
        raise
    except Exception as e:
        raise TodoAPIError(f"Unexpected error getting tasks by week: {str(e)}")
# Export MCP server instance
__all__ = [
    'mcp',
    'create_task',
    'list_tasks',
    'mark_task_complete',
    'update_task',
    'delete_task',
    'get_overdue_tasks',
    'get_task_summary',
    'get_tasks_by_week',
    'TodoAPIError',
    'AuthenticationError',
    'NotFoundError',
    'ForbiddenError'
]
