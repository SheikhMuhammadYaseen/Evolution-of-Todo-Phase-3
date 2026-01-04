"""Agent orchestration using Groq LLM for intent detection"""
import os
import json
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from openai import AsyncOpenAI

# Load environment variables
_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_current_dir)
_env_path = os.path.join(_project_root, '.env')
load_dotenv(_env_path)

from .prompts import get_instructions_with_filters
from ..tools.mcp_tools import (
    create_task,
    list_tasks,
    mark_task_complete,
    update_task,
    delete_task,
    get_overdue_tasks,
    get_task_summary,
    get_tasks_by_week
)
from ..tools.auth_context import get_jwt_token, get_user_id

# Configure OpenAI client (using Groq as OpenAI-compatible endpoint)
groq_api_key = os.getenv("GROQ_API_KEY")
groq_model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
if groq_api_key:
    client = AsyncOpenAI(
        api_key=groq_api_key,
        base_url="https://api.groq.com/openai/v1"
    )
    model = groq_model
else:
    client = None
    model = None


async def process_user_message(
    message: str,
    user_id: str,
    conversation_id: str | None = None
) -> Dict[str, Any]:
    """
    Process user message with AI-powered intent detection using Groq LLM.

    Args:
        message: User's natural language message
        user_id: User ID from authentication context
        conversation_id: Optional conversation ID for tracking

    Returns:
        Dict with response and conversation_id
    """
    if not client:
        return {
            "response": "I'm sorry, the AI service is not configured. Please set GROQ_API_KEY in the environment.",
            "conversation_id": conversation_id or user_id
        }

    try:
        # Get authentication context
        jwt_token = get_jwt_token()
        user_id_context = get_user_id()
        if not jwt_token or not user_id_context:
            return {
                "response": "Authentication error. Please refresh the page and sign in again.",
                "conversation_id": conversation_id or user_id
            }

        # Use AI to detect intent and extract parameters
        intent = await detect_intent_with_llm(message, user_id_context)

        # Execute appropriate action
        response = await execute_intent(intent, message)

        return {
            "response": response,
            "conversation_id": conversation_id or user_id
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "response": f"Sorry, I encountered an error: {str(e)}",
            "conversation_id": conversation_id or user_id
        }


async def detect_intent_with_llm(message: str, user_id: str) -> Dict[str, Any]:
    """
    Use Groq LLM to detect user intent and extract parameters.

    Args:
        message: User's natural language message
        user_id: User ID for context

    Returns:
        Dict with 'action' and 'params' keys
    """
    # System prompt for intent detection
    system_prompt = """You are a todo assistant that determines the user's intent from natural language messages.

Available actions:
1. "add" - User wants to create a new task
   Examples: "Add buy milk", "Create task for meeting", "Remember to call mom", "New task: review report"

2. "view" - User wants to see their tasks
   Examples: "Show my tasks", "What do I have", "List all todos", "Display pending tasks", "Show completed"

3. "complete" - User wants to mark a task as complete or incomplete
   Examples: "Done with buy milk", "Mark task 123 as complete", "Finished the report", "Undo task 1"

4. "update" - User wants to modify an existing task
   Examples: "Change task 123 to new title", "Update meeting to 3pm", "Rename buy milk to buy groceries"

5. "delete" - User wants to remove a task
   Examples: "Delete task 123", "Remove buy milk", "Get rid of task 5"

6. "summary" - User wants a summary or overview
   Examples: "Give me a summary", "What's my status", "Show stats", "How many tasks do I have"

7. "overdue" - User wants to see overdue tasks
   Examples: "What's overdue", "Show late tasks", "What am I behind on"

Return your answer as valid JSON with this format:
{
    "action": "add|view|complete|update|delete|summary|overdue|unknown",
    "params": {
        "task_id": "task ID or title (for complete/update/delete)",
        "title": "task title (for add/update)",
        "new_title": "new task title (for update)",
        "due_date": "ISO date string (for add/update)",
        "description": "task description (for add/update)",
        "status_filter": "pending|completed|all (for view)",
        "task_identifier": "user's reference to a task"
    }
}

Rules:
- If user says "show", "list", "display", "what", "get" followed by "tasks" or "todos", action is "view"
- If user says "add", "create", "new", "make", "remind me to", action is "add"
- If user says "complete", "done", "finish", "mark", "check", action is "complete"
- If user says "delete", "remove", "erase", "get rid of", action is "delete"
- If user says "update", "edit", "change", "modify", "rename", "reschedule", action is "update"
- If user asks for summary, status, report, stats, overview, action is "summary"
- If user asks for overdue, late, past due, action is "overdue"
- If intent is unclear, return "unknown" action
- Extract task ID if provided (numbers or quoted text)
- Extract task title if provided for add/update
- Extract due dates in ISO format if mentioned (YYYY-MM-DD)
- For "view", determine if they want filtering (pending/completed/all)"""

    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )

        # Parse JSON response
        result = json.loads(response.choices[0].message.content)
        return result
    except Exception as e:
        print(f"LLM intent detection error: {e}")
        # Fallback to "unknown" if LLM fails
        return {"action": "unknown", "params": {}}


async def execute_intent(intent: Dict[str, Any], message: str) -> str:
    """
    Execute the parsed intent using MCP tools.

    Args:
        intent: Parsed intent with action and params from LLM
        message: Original user message

    Returns:
        String response to user
    """
    action = intent.get('action', 'unknown')
    params = intent.get('params', {})

    try:
        if action == 'add':
            # Extract task details from params
            title = params.get('title') or params.get('task_identifier') or message
            description = params.get('description', '')
            due_date = params.get('due_date')

            result = await create_task(title=title, description=description, due_date=due_date)
            if isinstance(result, dict):
                return f"✓ I've added '{title}' to your tasks."
            return f"✓ Task created successfully."

        elif action == 'view':
            # Show all tasks or filtered
            status_filter = params.get('status_filter')
            result = await list_tasks(status=status_filter)

            if isinstance(result, list):
                tasks = result
            elif isinstance(result, dict) and 'items' in result:
                tasks = result['items']
            else:
                tasks = []

            if not tasks:
                return "You don't have any tasks yet. Say 'Add [task description]' to create one."
            return format_task_list(tasks)

        elif action == 'complete':
            # Handle both numeric IDs and title-based identification
            task_id = params.get('task_id') or params.get('task_identifier')

            # If it's a title, try to find task
            if task_id and not isinstance(task_id, int) and not str(task_id).isdigit():
                # Search by title
                all_tasks = await list_tasks()
                if isinstance(all_tasks, list):
                    matching_tasks = [
                        t for t in all_tasks
                        if task_id.lower() in str(t.get('title', '')).lower()
                    ]
                    if len(matching_tasks) == 1:
                        task_id = matching_tasks[0].get('id')
                    elif len(matching_tasks) > 1:
                        return f"I found multiple tasks matching '{task_id}'. Please specify which one by ID or title."
                    else:
                        return f"I couldn't find a task matching '{task_id}'. Would you like to see your tasks?"
                else:
                    return f"I couldn't find that task. Say 'Show tasks' to see what you have."

            # Mark complete/incomplete via API
            result = await mark_task_complete(task_identifier=task_id, new_status="complete")
            if isinstance(result, dict):
                return f"✓ Marked task as complete."
            return f"✓ Task status updated."

        elif action == 'delete':
            task_id = params.get('task_id') or params.get('task_identifier')

            if task_id and not isinstance(task_id, int) and not str(task_id).isdigit():
                # Search by title
                all_tasks = await list_tasks()
                if isinstance(all_tasks, list):
                    matching_tasks = [
                        t for t in all_tasks
                        if task_id.lower() in str(t.get('title', '')).lower()
                    ]
                    if len(matching_tasks) == 1:
                        task_id = matching_tasks[0].get('id')
                    elif len(matching_tasks) > 1:
                        return f"I found multiple tasks matching '{task_id}'. Please specify which one by ID."
                    else:
                        return f"I couldn't find a task matching '{task_id}'. Say 'Show tasks' to see what you have."

            result = await delete_task(task_identifier=task_id)
            if isinstance(result, str):
                return result
            return f"✓ Task deleted successfully."

        elif action == 'update':
            task_id = params.get('task_id') or params.get('task_identifier')
            new_title = params.get('title') or params.get('new_title')
            new_description = params.get('description')
            new_due_date = params.get('due_date')

            if task_id and not isinstance(task_id, int) and not str(task_id).isdigit():
                # Search by title
                all_tasks = await list_tasks()
                if isinstance(all_tasks, list):
                    matching_tasks = [
                        t for t in all_tasks
                        if task_id.lower() in str(t.get('title', '')).lower()
                    ]
                    if len(matching_tasks) == 1:
                        task_id = matching_tasks[0].get('id')
                    elif len(matching_tasks) > 1:
                        return f"I found multiple tasks matching '{task_id}'. Please specify which one."
                    else:
                        return f"I couldn't find a task matching '{task_id}'. Say 'Show tasks' to see what you have."

            result = await update_task(
                task_identifier=task_id,
                new_title=new_title,
                new_description=new_description,
                new_due_date=new_due_date
            )
            if isinstance(result, dict):
                updated_title = new_title or result.get('title', 'task')
                return f"✓ Updated task to '{updated_title}'."
            return f"✓ Task updated successfully."

        elif action == 'summary':
            result = await get_task_summary()
            return format_summary(result)

        elif action == 'overdue':
            result = await get_overdue_tasks()
            return format_overdue(result)

        elif action == 'unknown':
            return "I'm not sure what you want to do. Here are some examples:\n• 'Add buy milk' - create a task\n• 'Show my tasks' - view your tasks\n• 'Done with buy milk' - mark complete\n• 'Delete task milk' - remove a task"

        else:
            return f"I couldn't understand that action. Try: Add, Show tasks, Complete, Update, Delete, or Summary."

    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"Sorry, I couldn't do that: {str(e)}"


def format_task_list(tasks: list) -> str:
    """Format task list for display."""
    formatted = "📋 Your Tasks:\n\n"
    for task in tasks:
        status = "✓" if task.get('status') == 'complete' else "○"
        title = task.get('title', 'Untitled')
        task_id = task.get('id', '?')
        formatted += f"{status} [{task_id}] {title}\n"
    return formatted


def format_summary(summary: Dict[str, Any]) -> str:
    """Format task summary for display."""
    return (
        f"📊 Task Summary:\n"
        f"• Total tasks: {summary.get('total', 0)}\n"
        f"• Completed: {summary.get('completed', 0)}\n"
        f"• Pending: {summary.get('pending', 0)}\n"
        f"• Overdue: {summary.get('overdue', 0)}"
    )


def format_overdue(tasks: list) -> str:
    """Format overdue tasks for display."""
    if not tasks:
        return "✓ No overdue tasks! Good job! 🎉"
    formatted = "⚠️ Overdue Tasks:\n\n"
    for task in tasks:
        title = task.get('title', 'Untitled')
        task_id = task.get('id', '?')
        formatted += f"[{task_id}] {title}\n"
    return formatted
