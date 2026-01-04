# Phase III AI-Powered Todo Chatbot - Chatbot Service

AI chatbot service for natural language todo management using OpenAI Agents SDK and MCP.

## Features

- **Natural Language Understanding**: Process todo commands in conversational language
- **OpenAI Agents SDK**: Intent extraction and parameter parsing
- **MCP Integration**: Wrap Phase II REST APIs as agent tools
- **Session Management**: Persist conversation history per user
- **Error Handling**: Graceful degradation with user-friendly messages
- **Structured Logging**: JSON logs for debugging and monitoring

## Prerequisites

- Python 3.11+
- OpenAI API key
- Phase II backend running on `http://localhost:8000`

## Setup

1. **Install dependencies**:
   ```bash
   cd chatbot-service
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

3. **Environment variables**:
   - `OPENAI_API_KEY`: Your OpenAI API key (required)
   - `OPENAI_DEFAULT_MODEL`: Model to use (default: `gpt-4o`)
   - `PHASE2_API_URL`: Phase II backend URL (default: `http://localhost:8000`)
   - `CHATBOT_SERVICE_PORT`: Port for chatbot service (default: `8001`)

## Running the Service

```bash
# Development mode with auto-reload
uvicorn src.server:app --reload --port 8001

# Production mode
uvicorn src.server:app --host 0.0.0.0 --port 8001
```

The service will be available at `http://localhost:8001`

## API Endpoints

### `POST /chat/message`

Send a message to the AI agent.

**Headers**:
- `X-User-ID`: User ID from authenticated session
- `X-JWT-Token`: JWT access token for Phase II API calls

**Body**:
```json
{
  "message": "Add buy groceries tomorrow",
  "conversation_id": "optional-conversation-id"
}
```

**Response**:
```json
{
  "response": "I've added 'buy groceries' to your tasks for tomorrow.",
  "conversation_id": "user-123"
}
```

### `GET /health`

Health check endpoint.

**Response**:
```json
{
  "status": "healthy",
  "service": "chatbot-service",
  "version": "0.1.0"
}
```

## Architecture

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│  Next.js        │         │  Chatbot Service │         │  Phase II       │
│  Frontend       │◄───────►│  (FastAPI)       │◄───────►│  REST API       │
│                 │         │                  │         │  (Backend)      │
│  - Chat UI      │  HTTP   │  - Agents SDK    │  HTTP   │  - SQLModel     │
│  - Auth Session │  /chat  │  - MCP Tools     │  Auth   │  - Neon DB      │
│  - JWT Token    │         │  - Sessions      │  JWT    │  - Better Auth  │
└─────────────────┘         └──────────────────┘         └─────────────────┘
```

## Project Structure

```
chatbot-service/
├── src/
│   ├── __init__.py
│   ├── config.py           # Configuration management
│   ├── server.py            # FastAPI application
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── intents.py      # TypedDict definitions
│   │   ├── orchestrator.py # Agent orchestration
│   │   └── prompts.py      # System prompts
│   └── tools/
│       ├── __init__.py
│       ├── auth_context.py  # ContextVar for auth
│       └── mcp_tools.py     # MCP tool definitions
├── sessions/                # SQLite session storage
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Supported Commands

### Add Tasks
- "Add buy groceries tomorrow"
- "Create task: call dentist"
- "Remind me to review PR on Friday"

### View Tasks
- "Show my tasks"
- "What tasks do I have?"
- "List my todos"
- "Show pending tasks"
- "What's due tomorrow?"

### Natural Language Processing
- Extracts task titles, descriptions, and due dates
- Handles ambiguous commands by asking clarifying questions
- Filters tasks by status and due date
- Formats responses in readable format

## Error Handling

The agent handles errors gracefully:
- **401 Unauthorized**: "Your session expired. Please refresh and sign in again."
- **429 Rate Limit**: "I'm experiencing high demand. Please try again in a moment."
- **Network Errors**: "I couldn't connect to your todo list. Please try again."
- **Ambiguous Commands**: Asks clarifying questions

## Logging

Structured JSON logs for monitoring:
```json
{
  "event": "chat_success",
  "timestamp": "2026-01-01T12:00:00",
  "user_id": "user-123",
  "duration_seconds": 1.23,
  "response_length": 87
}
```

## Development

### Running Tests
```bash
# Manual acceptance testing per spec.md
# Automated tests deferred to Phase IV
```

### Code Quality
```bash
# Type checking
mypy src/

# Linting
flake8 src/
```

## Troubleshooting

**Agent not responding**:
- Check OPENAI_API_KEY is set correctly
- Verify Phase II backend is running on PHASE2_API_URL
- Check logs for error details

**Authentication errors**:
- Ensure X-User-ID and X-JWT-Token headers are provided
- Verify JWT token is valid and not expired

**Rate limiting**:
- OpenAI API has rate limits (60 requests/minute for tier 1)
- Agent automatically retries with exponential backoff

## License

Part of the Evolution of Todo project - Phase III
