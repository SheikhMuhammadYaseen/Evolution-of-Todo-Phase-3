"""TypedDict definitions for agent intent parameters"""
from typing_extensions import TypedDict
from typing import Optional


class TaskCreationParams(TypedDict):
    """Parameters for creating a new task via natural language"""
    title: str  # Required: task title extracted from user message
    description: Optional[str]  # Optional: task description/details
    due_date: Optional[str]  # Optional: due date in ISO format (YYYY-MM-DD)


class TaskFilterParams(TypedDict):
    """Parameters for filtering/viewing tasks via natural language"""
    status: Optional[str]  # Optional: "complete", "incomplete", or None for all
    due_date_filter: Optional[str]  # Optional: filter by due date (ISO format)
    search_term: Optional[str]  # Optional: search by keyword in title/description


class TaskStatusParams(TypedDict):
    """Parameters for marking tasks complete/incomplete via natural language"""
    task_identifier: str  # Task title or ID to identify which task
    new_status: str  # "complete" or "incomplete"


class TaskUpdateParams(TypedDict):
    """Parameters for updating task details via natural language"""
    task_identifier: str  # Task title or ID to identify which task
    new_title: Optional[str]  # Optional: new task title
    new_due_date: Optional[str]  # Optional: new due date in ISO format
    new_description: Optional[str]  # Optional: new task description
