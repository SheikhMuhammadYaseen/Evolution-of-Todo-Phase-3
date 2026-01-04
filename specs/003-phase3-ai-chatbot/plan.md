# Implementation Plan: Phase III AI-Powered Todo Chatbot

**Branch**: `003-phase3-ai-chatbot` | **Date**: 2026-01-01 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-phase3-ai-chatbot/spec.md`

## Summary

Phase III extends the Phase II full-stack web application with an AI-powered conversational chatbot interface that enables users to manage their todos using natural language commands. The implementation integrates OpenAI ChatKit for the chat UI, OpenAI Agents SDK for intent processing and orchestration, and Official MCP SDK to expose Phase II REST APIs as agent tools—all while preserving Phase II's backend and database schema unchanged.

**Primary Requirements**:
- Natural language chat interface for full todo CRUD operations
- OpenAI Agents SDK for intent extraction and command mapping
- MCP SDK integration with all Phase II REST API endpoints
- Inline confirmation buttons for destructive actions (delete, bulk updates)
- Authentication context propagation from frontend JWT to agent
- Comprehensive error handling and ambiguity resolution

**Technical Approach** (to be validated in research.md):
- Frontend: Add chat panel component using OpenAI ChatKit in Next.js
- Chatbot Service: Python backend service using OpenAI Agents SDK (separate from FastAPI)
- MCP Integration: Tool definitions wrapping Phase II REST endpoints
- Confirmation Flow: React state management for multi-turn confirmation dialogs
- Security: JWT token forwarding from frontend session → agent → Phase II APIs
- No new backend endpoints: All operations via existing Phase II CRUD APIs

## Technical Context

**Language/Version**:
- Backend: Python 3.11+ (agent service), unchanged from Phase II
- Frontend: TypeScript 5.x (Next.js), unchanged from Phase II

**Primary Dependencies**:
- **New (Phase III)**:
  - Frontend: OpenAI ChatKit (chat UI components and state management)
  - Agent Backend: OpenAI Agents SDK (Python), Official MCP SDK (Python)
  - Runtime: OpenAI API access (GPT-4 or later for intent processing)
- **Existing (Phase II - reused)**:
  - Backend: FastAPI, SQLModel, PyJWT, psycopg2-binary, uvicorn
  - Frontend: Next.js 16+, React 19, Better Auth, Tailwind CSS

**Storage**: Neon Serverless PostgreSQL (unchanged from Phase II - no schema modifications)

**Testing**: Manual acceptance testing (automated tests deferred to Phase IV per constitution)

**Target Platform**:
- Agent Backend: Python ASGI service (development: local, production: same as FastAPI backend)
- Frontend: Modern web browsers with WebSocket support (Chrome, Firefox, Safari, Edge latest 2 versions)
- Desktop-first (mobile optimization deferred to Phase IV)

**Project Type**: Web application with conversational AI (extends Phase II full-stack monorepo)

**Performance Goals**:
- Agent response latency: <5 seconds for simple commands (SC-001, SC-002)
- Intent recognition accuracy: 90% on first attempt (SC-003)
- Chat interface load: <2 seconds from page load (SC-009)
- Zero unauthorized access across user boundaries (SC-005)

**Constraints**:
- **Phase III Boundaries (per constitution)**:
  - ❌ No new FastAPI endpoints - reuse Phase II APIs via MCP tools
  - ❌ No database schema changes - work with existing Task model
  - ❌ No autonomous agents - all actions user-initiated via chat
  - ❌ No distributed architecture (Kafka, Dapr deferred to Phase V)
  - ✅ Controlled frontend updates allowed for chat integration
- **Technical**:
  - Agent responses must complete within 10 seconds or show progress (SC-016, FR-016)
  - OpenAI API rate limits (estimate: 60 requests/minute tier 1, to be confirmed)
  - Session-based chat history only (no persistence across page refreshes)
  - English language only (multi-language deferred to Phase IV)

**Scale/Scope**:
- Target: Same as Phase II (1-100 concurrent users)
- Chat history: ~50 messages per session (session-based, not persisted)
- Agent calls: Estimate 3-5 OpenAI API calls per user command (intent + tool execution)
- New codebase: ~2,000-3,000 lines (chat UI + agent service + MCP tools)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Phase Boundary Compliance

**Phase III Requirements** (from constitution V):
- ✅ AI-Powered Todo Chatbot with natural language interface
- ✅ OpenAI ChatKit for chat UI components
- ✅ OpenAI Agents SDK for conversational AI and agent orchestration
- ✅ Official MCP SDK for tool integration
- ✅ Integrates with existing Phase II full-stack application
- ✅ Controlled frontend updates for chat interface
- ❌ No distributed architecture (Kafka, Dapr deferred to Phase V)

**Prohibited Features** (Phase IV/V):
- ❌ No horizontal scaling infrastructure (load balancing, Redis cache) - Phase IV
- ❌ No database replication or sharding - Phase IV
- ❌ No Kubernetes orchestration - Phase V
- ❌ No Kafka event streaming - Phase V
- ❌ No microservices decomposition - Phase V

**Backend Preservation** (from spec constraints):
- ✅ Zero new FastAPI endpoints (FR-017)
- ✅ Zero database schema changes (FR-018)
- ✅ No autonomous background tasks (FR-019)
- ✅ All actions triggered by user messages in chat

**Verdict**: ✅ **PASS** - All features belong to Phase III; no phase boundary violations

### Technology Stack Compliance

**Backend** (from constitution VI):
- ✅ Python 3.11+ (approved language)
- ✅ FastAPI (unchanged from Phase II, not modified)
- ✅ SQLModel (unchanged from Phase II, not modified)
- ✅ Neon DB (unchanged from Phase II, no migrations)
- ✅ Better Auth + JWT (unchanged from Phase II)
- ✅ OpenAI Agents SDK (approved for Phase III+)
- ✅ Official MCP SDK (approved for Phase III+)

**Frontend** (from constitution VI):
- ✅ Next.js 16+ (unchanged from Phase II)
- ✅ TypeScript (unchanged from Phase II)
- ✅ Better Auth integration (unchanged from Phase II)
- ✅ Responsive design (Phase II foundation preserved)
- ✅ OpenAI ChatKit (approved for Phase III+)

**Verdict**: ✅ **PASS** - All technologies approved for Phase III

### SDD Compliance

**Spec-Driven Development** (constitution I-IV):
- ✅ Specification created and validated (`/sp.specify` complete)
- ✅ Clarifications resolved (user confirmed requirements)
- ⏳ Planning phase (this document - `/sp.plan` in progress)
- ⏳ Task decomposition (next: `/sp.tasks`)
- ⏳ Agent-driven implementation (next: `/sp.implement`)
- ✅ No manual coding allowed - all code generated by Claude Code

**Verdict**: ✅ **ON TRACK** - Following SDD sequence correctly

## Project Structure

### Documentation (this feature)

```text
specs/003-phase3-ai-chatbot/
├── spec.md                  # Feature specification (/sp.specify output)
├── plan.md                  # This file (/sp.plan command output)
├── research.md              # Phase 0 output (technology decisions)
├── data-model.md            # Phase 1 output (chat entities, no DB changes)
├── quickstart.md            # Phase 1 output (how to use chatbot)
├── contracts/               # Phase 1 output (MCP tool definitions)
│   ├── mcp-tools.yaml       # MCP tool schemas for Phase II APIs
│   └── agent-config.yaml    # Agent configuration and prompts
├── checklists/              # Quality validation
│   └── requirements.md      # Spec validation checklist
└── tasks.md                 # Phase 2 output (/sp.tasks - NOT created by /sp.plan)
```

### Source Code (repository root - extends Phase II structure)

```text
# Phase II Structure (UNCHANGED - not modified by Phase III)
backend/
├── src/
│   ├── models/              # Task, User models (unchanged)
│   ├── services/            # TaskService, AuthService (unchanged)
│   ├── api/                 # FastAPI routers (unchanged)
│   └── core/                # Config, dependencies (unchanged)
└── tests/                   # (existing tests unchanged)

# Phase III Additions (NEW)
chatbot-service/
├── src/
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── orchestrator.py  # OpenAI Agents SDK orchestration
│   │   ├── intents.py       # Intent detection and parsing
│   │   └── prompts.py       # System prompts and templates
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── mcp_tools.py     # MCP tool definitions
│   │   ├── task_tools.py    # Wrappers for Phase II APIs
│   │   └── auth_context.py  # JWT token forwarding
│   ├── server.py            # Agent service entry point
│   └── config.py            # OpenAI API config
├── requirements.txt         # OpenAI SDK, MCP SDK dependencies
└── tests/                   # (manual testing Phase III)

frontend/
├── src/
│   ├── components/
│   │   ├── chat/            # NEW: Chat UI components
│   │   │   ├── ChatPanel.tsx          # Main chat container
│   │   │   ├── MessageList.tsx        # Message history display
│   │   │   ├── MessageInput.tsx       # User input field
│   │   │   ├── ChatMessage.tsx        # Individual message bubble
│   │   │   ├── ConfirmationDialog.tsx # Inline confirmation buttons
│   │   │   └── TypingIndicator.tsx    # Loading state
│   │   ├── tasks/           # (existing from Phase II - unchanged)
│   │   └── layout/          # (existing from Phase II - unchanged)
│   ├── services/
│   │   ├── chat/            # NEW: Chat API and state
│   │   │   ├── chatService.ts         # WebSocket/HTTP to agent service
│   │   │   ├── chatStore.ts           # Chat state management
│   │   │   └── messageFormatter.ts    # Message rendering logic
│   │   ├── api/             # (existing from Phase II - unchanged)
│   │   └── auth/            # (existing from Phase II - unchanged)
│   ├── app/
│   │   ├── dashboard/       # (existing from Phase II)
│   │   │   └── chat/        # NEW: Chat route
│   │   │       └── page.tsx # Chat page component
│   │   └── ...              # (other routes unchanged)
│   └── types/
│       └── chat.ts          # NEW: Chat-related TypeScript types
└── tests/                   # (existing tests unchanged)
```

**Structure Decision**:
- **Chatbot Service Separation**: New `chatbot-service/` directory at repo root (sibling to `backend/`, `frontend/`) isolates agent logic from FastAPI backend per SDD principle of modularity. Agent service runs as separate Python process but shares deployment environment with backend.
- **Frontend Chat Module**: New `components/chat/` and `services/chat/` directories encapsulate all chat functionality without modifying existing Phase II components, adhering to "controlled frontend updates" constraint.
- **No Backend Modifications**: Phase II `backend/` directory untouched - all integration via MCP SDK calling existing REST endpoints.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**No Violations Detected** - Constitution Check passed all gates. Phase III implementation adheres to:
- Phase boundary enforcement (no Phase IV/V features)
- Technology stack standards (approved tech only)
- SDD governance (spec-first, no manual coding)
- Backend preservation (no new endpoints, no schema changes)

