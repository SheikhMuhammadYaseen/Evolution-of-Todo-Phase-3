# Phase III Technical Research: AI-Powered Todo Chatbot

**Date**: 2026-01-01
**Status**: Complete

## Executive Summary

This document captures technical decisions for Phase III implementation, which adds conversational AI capabilities to the Phase II Next.js + FastAPI todo application using OpenAI ChatKit, OpenAI Agents SDK, and Official MCP SDK.

---

## 1. OpenAI Agents SDK Integration

### Decision: Installation and Configuration

**Chosen**: OpenAI Agents SDK version 0.6.4+ via pip for Python 3.11+

```bash
pip install openai-agents
```

**Environment Configuration**:
- `OPENAI_API_KEY` for automatic SDK configuration
- `OPENAI_DEFAULT_MODEL=gpt-4o` for consistent model usage
- `OPENAI_TRACING_DISABLED=false` for debugging

**Rationale**: Lightweight, production-ready framework with automatic schema generation and provider-agnostic design.

**Alternatives Rejected**:
- LangChain: Too heavyweight with many abstractions
- Custom Implementation: Requires building conversation management from scratch
- OpenAI Assistants API: Server-side state conflicts with stateless Phase II architecture

---

### Decision: Agent Configuration with System Prompts

**Chosen**: Dynamic function-based instructions with user context injection

```python
from agents import Agent

async def get_instructions(context, agent):
    user_id = context.context.get("user_id")
    return f"""You are a helpful todo assistant for user {user_id}.

Your role:
- Help users manage todo tasks via natural language
- Be conversational and friendly
- Confirm destructive actions (delete)
- Use provided tools to interact with the todo API

Guidelines:
- Extract task details from natural language
- Handle ambiguity by asking clarifying questions
- Always verify user identity matches task ownership
"""

todo_agent = Agent(
    name="TodoAssistant",
    instructions=get_instructions,
    model="gpt-4o",
    tools=[add_task, list_tasks, update_task, delete_task, mark_complete]
)
```

**Rationale**: Dynamic instructions allow user-specific context injection, preventing scope creep and reducing hallucination.

**Alternatives Rejected**:
- Static String Instructions: Cannot inject user-specific context
- Few-Shot Examples: Deferred to Phase IV - adds complexity without proven need
- Multiple Specialized Agents: Overkill for todo domain, consider for Phase V

---

### Decision: Intent Extraction via Pydantic TypedDicts

**Chosen**: Automatic schema generation from Python type hints with strict mode

```python
from typing_extensions import TypedDict
from agents import function_tool

class TaskCreationParams(TypedDict):
    title: str
    description: str | None
    due_date: str | None  # ISO format

@function_tool
async def add_task(params: TaskCreationParams, ctx) -> str:
    """Create a new todo task.

    Args:
        params: Task details including title (required), description and due_date (optional)

    Returns:
        Confirmation message with task ID
    """
    user_id = ctx.context.get("user_id")
    # Call Phase II REST API via MCP tool
    ...
```

**Rationale**: SDK generates JSON schema automatically, Pydantic provides validation, docstrings become tool descriptions.

**Alternatives Rejected**:
- Manual Intent Classification: Reinvents SDK capabilities, error-prone
- Regex Pattern Matching: Brittle, doesn't handle natural language variation
- Separate Intent Router Agent: Adds latency for simple domain

---

### Decision: Rate Limiting and Error Handling

**Chosen**: Exponential backoff with tenacity library

```python
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import openai

@retry(
    retry=retry_if_exception_type(openai.RateLimitError),
    wait=wait_exponential(multiplier=1, min=2, max=60),
    stop=stop_after_attempt(5)
)
async def call_agent_with_retry(agent, user_message, context):
    result = await agent.run(user_message, context=context)
    return result
```

**Rationale**: OpenAI recommends exponential backoff, tenacity is production-ready, prevents thundering herd problem.

**Alternatives Rejected**:
- Manual Retry Logic: Error-prone, reinvents tested patterns
- Fixed Delay Retry: Can cause thundering herd problem
- No Retry Logic: Poor user experience on transient failures

---

## 2. Official MCP SDK Integration

### Decision: REST API Wrapping with FastMCP

**Chosen**: FastMCP server wrapping Phase II REST APIs with httpx

```python
import httpx
from mcp.server.fastmcp import FastMCP
from contextvars import ContextVar

# Thread-safe request-scoped context
jwt_token_context: ContextVar[str] = ContextVar('jwt_token', default='')
user_id_context: ContextVar[str] = ContextVar('user_id', default='')

# HTTP client with auth injection
async def add_auth_header(request: httpx.Request):
    token = jwt_token_context.get()
    if token:
        request.headers["Authorization"] = f"Bearer {token}"

api_client = httpx.AsyncClient(
    base_url=os.getenv("PHASE2_API_URL", "http://localhost:8000"),
    timeout=30.0,
    event_hooks={"request": [add_auth_header]}
)

mcp = FastMCP("phase2-todo-api")

@mcp.tool()
async def create_task(title: str, description: str = "", due_date: str = None) -> dict:
    """Create a new todo task in Phase II backend."""
    user_id = user_id_context.get()
    response = await api_client.post(f"/users/{user_id}/tasks", json={...})
    return response.json()
```

**Rationale**: FastMCP simplifies MCP protocol, httpx supports async, ContextVar provides thread-safe storage, event hooks eliminate repetition.

**Alternatives Rejected**:
- Direct OpenAI Tools Without MCP: MCP provides standardized protocol and better separation
- requests Library: Synchronous only, doesn't match async architecture
- Global Variables for Tokens: Not thread-safe for concurrent requests

---

### Decision: Authentication Context Forwarding

**Chosen**: ContextVar with httpx event hooks for automatic JWT injection

```python
# Set context from agent request
def set_auth_context(token: str, user_id: str):
    jwt_token_context.set(token)
    user_id_context.set(user_id)

# Event hook automatically injects JWT
async def add_auth_header(request: httpx.Request):
    token = jwt_token_context.get()
    if token:
        request.headers["Authorization"] = f"Bearer {token}"
        request.headers["User-Agent"] = "Phase3-AI-Chatbot-Agent/1.0"
```

**Rationale**: ContextVar is thread-safe, httpx event hooks eliminate repetitive header code, compatible with async/await patterns.

**Alternatives Rejected**:
- Pass JWT as Parameter to Every Tool: Verbose, error-prone
- Global Variables: Not thread-safe, race conditions with concurrent requests
- Custom HTTP Client Per Request: Inefficient, loses connection pooling

---

### Decision: Error Propagation Strategy

**Chosen**: Custom exception hierarchy with structured error messages

```python
class TodoAPIError(Exception):
    def __init__(self, message: str, status_code: int = None):
        self.message = message
        self.status_code = status_code

class AuthenticationError(TodoAPIError): pass
class NotFoundError(TodoAPIError): pass
class ForbiddenError(TodoAPIError): pass

@mcp.tool()
async def delete_task(task_id: int) -> str:
    user_id = user_id_context.get()
    response = await api_client.delete(f"/users/{user_id}/tasks/{task_id}")

    if response.status_code == 404:
        raise NotFoundError(f"Task {task_id} not found", 404)
    elif response.status_code == 403:
        raise ForbiddenError(f"No permission to delete task {task_id}", 403)
    ...
```

**Rationale**: Exceptions provide structured error handling, custom hierarchy allows specific handling, messages are agent-readable and user-friendly.

**Alternatives Rejected**:
- Return Error Dicts: Requires checking every tool result, error-prone
- Generic Exception: Loses type information, harder to handle specifically
- Expose Raw HTTP Status Codes: Too technical for agent

---

## 3. OpenAI ChatKit Integration

### Decision: Installation for Next.js 16 / React 19

**Chosen**: @openai/chatkit-react npm package version 1.4.0+

```bash
npm install @openai/chatkit-react
```

**Rationale**: Official React package from OpenAI, React 19 compatible, provides hooks and JSX helpers, drop-in chat solution.

**Alternatives Rejected**:
- Custom Chat UI from Scratch: Requires building message rendering, input handling, streaming
- Vercel AI SDK: Lower-level, requires more custom UI work
- Socket.io + Custom Components: Reinvents ChatKit capabilities

---

### Decision: Chat Component Architecture

**Chosen**: Self-hosted architecture with custom FastAPI agent service

**Architecture**:
```
Next.js Frontend → Chatbot Service (FastAPI) → Phase II REST API
  - ChatKit UI       - ChatKit SDK              - SQLModel
  - Better Auth      - Agents SDK               - Neon DB
  - JWT Session      - MCP Tools                - Better Auth
```

**Frontend Component**:
```typescript
'use client';
import { ChatKit } from '@openai/chatkit-react';

export default function ChatPage() {
  const { data: session } = useSession();
  const [clientSecret, setClientSecret] = useState(null);

  useEffect(() => {
    async function initChat() {
      const response = await fetch('/api/chat/init', {
        headers: { Authorization: `Bearer ${session.accessToken}` }
      });
      const { client_secret } = await response.json();
      setClientSecret(client_secret);
    }
    initChat();
  }, [session]);

  return clientSecret ? <ChatKit clientSecret={clientSecret} /> : <div>Loading...</div>;
}
```

**Rationale**: Self-hosted provides full control over authentication, separates ChatKit session management from Phase II backend, JWT flows cleanly.

**Alternatives Rejected**:
- OpenAI-Hosted ChatKit: Requires separate authentication, doesn't integrate with Better Auth
- Integrate into Phase II Backend: Violates single responsibility, couples AI to core backend
- Frontend Direct to Phase II API: Bypasses agent orchestration

---

### Decision: Communication Protocol

**Chosen**: HTTP polling for Phase III, defer WebSocket to Phase V

**Rationale**: ChatKit handles protocol internally, HTTP polling is simpler for Phase III, WebSocket deferred to distributed architecture in Phase V.

**Protocol Comparison**:
- HTTP Polling: Medium latency, low complexity, ✅ good for Phase III
- WebSocket: Low latency, medium complexity, deferred to Phase V
- WebRTC: Very low latency, high complexity, only for audio/video

---

### Decision: Inline Confirmation Buttons

**Chosen**: ChatKit Button widgets with ActionConfig

```python
from chatkit import Button, Card, ActionConfig

async def handle_delete_request(task_id: int, task_title: str):
    confirmation = Card(
        title="Confirm Deletion",
        description=f"Delete '{task_title}'? This cannot be undone.",
        confirm=Button(
            label="Delete Task",
            color="danger",
            onClickAction=ActionConfig(
                type="confirm_delete",
                payload={"task_id": task_id},
                handler="server"
            )
        ),
        cancel=Button(
            label="Cancel",
            color="secondary",
            onClickAction=ActionConfig(type="cancel_delete", handler="server")
        )
    )
    return confirmation
```

**Rationale**: Button component provides rich styling, ActionConfig links to backend handlers, server-side handler processes actions securely.

**Alternatives Rejected**:
- Client-Side Confirmation Dialogs: Less integrated with chat flow
- Text-Based Confirmation: Poor UX, error-prone typing
- No Confirmation: Violates safety principles

---

## 4. Authentication Flow

### Decision: JWT Extraction from Better Auth

**Chosen**: Better Auth's `useSession` hook and `auth.api.getSession()`

**Client-Side**:
```typescript
import { useSession } from 'better-auth/react';

export function useChatAuth() {
  const { data: session } = useSession();
  return {
    accessToken: session?.accessToken,
    userId: session?.user?.id,
    isAuthenticated: !!session?.user
  };
}
```

**Server-Side**:
```typescript
import { auth } from '@/lib/auth';

const session = await auth.api.getSession({ headers: request.headers });
const accessToken = session.accessToken;
```

**Rationale**: Better Auth provides built-in JWT management, HttpOnly cookies store JWT securely, session persists across refreshes.

**Alternatives Rejected**:
- NextAuth.js: Better Auth already specified in constitution
- Manual Cookie Parsing: Error-prone, bypasses Better Auth security
- Local Storage: Vulnerable to XSS attacks

---

### Decision: Multi-Hop JWT Forwarding

**Chosen**: Custom HTTP headers with validation at each layer

**Data Flow**:
```
Next.js Frontend → Authorization: Bearer <JWT>
  ↓
Next.js API Route → X-JWT-Token: <JWT>, X-User-ID: <user_id>
  ↓
Chatbot Service → Authorization: Bearer <JWT>
  ↓
Phase II REST API
```

**Implementation**:
```typescript
// Next.js API Route
const response = await fetch(`${process.env.CHATBOT_SERVICE_URL}/chat/message`, {
  headers: {
    'X-User-ID': session.user.id,
    'X-JWT-Token': session.accessToken
  }
});
```

```python
# Chatbot Service
@app.post("/chat/message")
async def process_message(x_user_id: str = Header(...), x_jwt_token: str = Header(...)):
    jwt_token_context.set(x_jwt_token)
    user_id_context.set(x_user_id)
    # MCP tools automatically use context
```

**Rationale**: Custom headers carry auth context, each layer validates before forwarding, ContextVar provides thread-safe storage.

**Alternatives Rejected**:
- Pass JWT in Request Body: Non-standard, harder to extract
- Create New Session in Agent: Violates single source of truth
- Skip Agent Validation: Security risk

---

### Decision: Token Validation and Renewal

**Chosen**: Better Auth handles validation and refresh, propagate 401 errors to trigger re-authentication

**Token Lifecycle**:
1. User signs in → Better Auth issues JWT
2. JWT stored in HttpOnly cookie
3. Frontend → JWT in cookie → API route validates
4. JWT forwarded to agent → forwarded to Phase II
5. If expired → Phase II returns 401
6. 401 propagated → Better Auth refresh triggered
7. If refresh fails → redirect to sign-in

**Rationale**: Better Auth handles token refresh automatically, centralized authentication logic, Phase II API is authoritative for validation.

**Alternatives Rejected**:
- Chatbot Service Validates/Refreshes: Duplicates Better Auth logic
- Long-Lived Tokens: Security risk
- Manual Frontend Refresh: Better Auth handles automatically

---

## 5. Deployment Architecture

### Decision: Separate Chatbot Service Process

**Chosen**: Agent service as separate FastAPI process on port 8001

**Architecture**:
```
┌─────────────────────────────────────────┐
│  Development Environment                 │
│  ┌────────────┐  ┌────────────┐  ┌────┐│
│  │ Next.js    │  │ Agent      │  │ P2 ││
│  │ :3000      │  │ :8001      │  │ :8k││
│  └────────────┘  └────────────┘  └────┘│
│         └──────────┬──────────┘         │
│                    ↓                     │
│          Neon DB (PostgreSQL)           │
└─────────────────────────────────────────┘
```

**Startup**:
```bash
# Terminal 1: Phase II Backend
cd backend && uvicorn main:app --reload --port 8000

# Terminal 2: Chatbot Service
cd chatbot-service && uvicorn main:app --reload --port 8001

# Terminal 3: Next.js Frontend
cd frontend && npm run dev
```

**Rationale**: Separate process provides clear separation, independent scaling, easier debugging, preparation for Phase V microservices.

**Alternatives Rejected**:
- Integrate into Phase II Backend: Violates single responsibility
- Serverless Functions: Adds deployment complexity for Phase III
- Chatbot Service in Next.js: Python code doesn't run in Node.js

---

### Decision: HTTP REST Communication

**Chosen**: HTTP REST for all service-to-service communication (Phase III)

**Protocol**:
- Frontend → Chatbot Service: HTTP POST `/chat/message`
- Chatbot Service → Phase II: HTTP via MCP tools (GET, POST, PATCH, DELETE)
- Content-Type: application/json

**Rationale**: HTTP REST is simple, sufficient for Phase III, compatible with existing Phase II architecture.

**Alternatives Deferred to Phase V**:
- gRPC: Adds complexity without proven performance need
- GraphQL: Overkill for simple chat exchange
- Message Queue: Async processing not needed for chat
- WebSocket: HTTP polling sufficient for Phase III

---

### Decision: Environment Configuration

**Chosen**: `.env` files for local development, environment variables for production

**.env** (Chatbot Service):
```bash
OPENAI_API_KEY=sk-...
OPENAI_DEFAULT_MODEL=gpt-4o
PHASE2_API_URL=http://localhost:8000
OPENAI_TRACING_DISABLED=false
```

**.env.local** (Next.js Frontend):
```bash
BETTER_AUTH_SECRET=<random-key>
BETTER_AUTH_URL=http://localhost:3000
CHATBOT_SERVICE_URL=http://localhost:8001
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Rationale**: `.env` files are standard for local development, environment variables work in all deployment environments, `pydantic-settings` provides validation.

**Alternatives Rejected**:
- Hardcoded Configuration: Security risk
- JSON Config Files: Less standard
- Centralized Config Service: Overkill for Phase III
- Secrets Manager: Deferred to production deployment

---

## 6. Confirmation Flow Implementation

### Decision: Session Management

**Chosen**: OpenAI Agents SDK Sessions with SQLiteSession

```python
from agents.sessions import SQLiteSession

def get_user_session(user_id: str) -> SQLiteSession:
    return SQLiteSession(
        db_path=f"./sessions/{user_id}.db",
        ttl=3600  # 1 hour timeout
    )

async def process_user_message(message: str, user_id: str, jwt_token: str):
    session = get_user_session(user_id)
    result = await Runner.run(
        agent=todo_agent,
        messages=[{"role": "user", "content": message}],
        session=session,
        max_turns=10
    )
    return result.final_response
```

**Rationale**: SQLiteSession provides persistent conversation history, TTL-based expiration, per-user isolation, preparation for DaprSession in Phase V.

**Alternatives Rejected**:
- Manual History Management: Requires calling `.to_input_list()` manually
- OpenAI Conversations Session: Requires OpenAI-hosted storage
- In-Memory Only: Loses context on restart
- Redis: Deferred to Phase V

---

### Decision: Button Callbacks

**Chosen**: Server-side ActionConfig handlers

```python
@app.post("/chat/action")
async def handle_chat_action(action: dict, x_user_id: str = Header(...)):
    action_type = action.get("type")
    payload = action.get("payload", {})

    if action_type == "confirm_delete":
        task_id = payload["task_id"]
        await delete_task_tool(task_id)
        return {"message": f"Task deleted.", "success": True}

    elif action_type == "cancel_action":
        return {"message": "Action cancelled.", "success": True}
```

**Rationale**: Server-side handlers ensure secure execution, payload carries context, no custom JavaScript needed.

**Alternatives Rejected**:
- Text-Based Confirmation: Poor UX
- Client-Side JavaScript Alerts: Not integrated
- Handler="client" for Destructive Actions: Security risk

---

### Decision: Timeout Handling

**Chosen**: TTL-based session expiration (1 hour) with 5-minute confirmation timeout

```python
pending_confirmations = {}

async def request_confirmation(user_id: str, action_type: str, payload: dict):
    confirmation_id = f"{user_id}_{action_type}_{int(time.time())}"
    expiry = datetime.now() + timedelta(minutes=5)

    pending_confirmations[confirmation_id] = {
        "user_id": user_id,
        "action_type": action_type,
        "payload": payload,
        "expiry": expiry
    }

    return Card(
        title="Confirm Action",
        description="This expires in 5 minutes.",
        confirm=Button(...),
        cancel=Button(...)
    )
```

**Rationale**: Explicit timeouts prevent stale confirmations, periodic cleanup prevents memory leaks, clear error messages guide users.

**Alternatives Rejected**:
- No Timeout: Memory leak risk, confusing UX
- Very Short Timeout (30s): Too aggressive
- Database Storage: Overkill for Phase III
- Redis with TTL: Deferred to Phase V

---

## Implementation Priorities

### Phase III MVP
1. Basic chatbot with CRUD operations via natural language
2. Inline confirmation buttons for destructive actions
3. Authentication context propagation
4. Error handling and ambiguity resolution

### Deferred to Phase V
- WebSocket for real-time updates
- gRPC for service-to-service communication
- Distributed sessions with DaprSession
- Redis caching for performance

### Security First
- JWT validation at every layer
- No hardcoded secrets in code
- Server-side validation for all actions
- Clear audit trail via logging

### User Experience
- Friendly error messages (never expose technical details)
- Confirmation flows for destructive actions
- Graceful degradation on failures
- Progress indicators for long operations

---

## Conclusion

All technical unknowns from the planning phase have been resolved with concrete decisions backed by research. The implementation strategy balances Phase III requirements (conversational AI) with Phase II preservation (no backend changes) while preparing for Phase V evolution (distributed architecture).

Next steps:
1. Generate data-model.md (chat entities, no DB schema changes)
2. Generate contracts/ (MCP tool definitions)
3. Generate quickstart.md (how to use chatbot)
4. Proceed to `/sp.tasks` for implementation breakdown
