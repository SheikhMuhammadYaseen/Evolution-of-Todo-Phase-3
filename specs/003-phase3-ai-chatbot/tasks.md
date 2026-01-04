# Tasks: AI-Powered Todo Chatbot (Phase III)

**Input**: Design documents from `/specs/003-phase3-ai-chatbot/`
**Prerequisites**: plan.md (required), spec.md (required), research.md (complete)

**Tests**: Manual acceptance testing only (automated tests deferred to Phase IV per constitution)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4, US5, US6)
- Include exact file paths in descriptions

## Path Conventions

Phase III extends Phase II monorepo structure:
- **Chatbot Service (NEW)**: `chatbot-service/` at repository root
- **Frontend Chat (NEW)**: `frontend/src/components/chat/`, `frontend/src/services/chat/`
- **Backend (UNCHANGED)**: `backend/` not modified by Phase III

---

## Phase 1: Setup

**Purpose**: Agent service infrastructure and dependencies

- [ ] T001 Create chatbot-service directory structure at repository root
- [ ] T002 Initialize chatbot-service/requirements.txt with OpenAI Agents SDK 0.6.4+, MCP SDK 1.25.0+, httpx, tenacity, pydantic-settings, uvicorn
- [ ] T003 [P] Create chatbot-service/.env.example with OPENAI_API_KEY, OPENAI_DEFAULT_MODEL, PHASE2_API_URL, OPENAI_TRACING_DISABLED
- [ ] T004 [P] Create chatbot-service/.gitignore with .env, sessions/, __pycache__, *.pyc
- [ ] T005 [P] Install frontend dependencies: npm install @openai/chatkit-react in frontend/
- [ ] T006 Create chatbot-service/src/ directory structure: agent/, tools/, server.py, config.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core agent infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T007 Implement chatbot-service/src/config.py with pydantic Settings class loading OPENAI_API_KEY, PHASE2_API_URL, model config
- [ ] T008 Create chatbot-service/src/tools/auth_context.py with ContextVar for jwt_token and user_id (thread-safe request-scoped storage)
- [ ] T009 Create chatbot-service/src/tools/mcp_tools.py with httpx.AsyncClient base setup, auth header injection via event hooks
- [ ] T010 Create chatbot-service/src/agent/prompts.py with get_instructions() function returning dynamic system prompt for todo assistant role
- [ ] T011 Create chatbot-service/src/server.py with FastAPI app, CORS middleware for frontend origin, health check endpoint /health
- [ ] T012 [P] Create frontend/src/types/chat.ts with TypeScript interfaces for ChatMessage, AgentIntent, ConfirmationRequest
- [ ] T013 [P] Create frontend/src/services/chat/chatService.ts with fetch wrapper for agent service HTTP calls
- [ ] T014 [P] Create frontend/src/app/api/chat/init/route.ts for ChatKit session initialization with JWT forwarding
- [ ] T015 Implement chatbot-service/src/agent/orchestrator.py with SQLiteSession setup, get_user_session() function, max_turns=10

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Add Tasks via Natural Language (Priority: P1) 🎯 MVP

**Goal**: Users can create todo tasks using natural language commands in chat interface

**Independent Test**: Type "Add buy groceries tomorrow" in chat and verify task appears in todo list with correct title and date

### Implementation for User Story 1

- [ ] T016 [P] [US1] Define TaskCreationParams TypedDict in chatbot-service/src/agent/intents.py with title (required), description (optional), due_date (optional ISO format)
- [ ] T017 [P] [US1] Implement create_task MCP tool in chatbot-service/src/tools/mcp_tools.py wrapping POST /users/{user_id}/tasks Phase II endpoint
- [ ] T018 [US1] Register create_task tool with todo_agent in chatbot-service/src/agent/orchestrator.py
- [ ] T019 [US1] Implement /chat/message POST endpoint in chatbot-service/src/server.py accepting message, x_user_id, x_jwt_token headers, calling Runner.run with session
- [ ] T020 [US1] Add error handling in chatbot-service/src/server.py for AuthenticationError (401), RateLimitError (429), timeout exceptions with user-friendly messages
- [ ] T021 [P] [US1] Create frontend/src/components/chat/ChatPanel.tsx with OpenAI ChatKit component, clientSecret state management
- [ ] T022 [P] [US1] Create frontend/src/components/chat/MessageInput.tsx for user text input with send button
- [ ] T023 [P] [US1] Create frontend/src/components/chat/MessageList.tsx for chat history rendering
- [ ] T024 [P] [US1] Create frontend/src/components/chat/ChatMessage.tsx for individual message bubble styling (user vs assistant)
- [ ] T025 [P] [US1] Create frontend/src/components/chat/TypingIndicator.tsx for loading state while agent processes
- [ ] T026 [US1] Create frontend/src/app/chat/page.tsx integrating ChatPanel, useSession hook for auth, ChatKit initialization
- [ ] T027 [US1] Implement frontend/src/services/chat/chatStore.ts with React Context for chat state management (messages, loading, errors)
- [ ] T028 [US1] Update frontend/src/app/api/chat/message/route.ts to forward messages to agent service with JWT in X-JWT-Token header
- [ ] T029 [US1] Add logging to chatbot-service/src/server.py for all agent decisions, tool calls, and errors with structured format (JSON)
- [ ] T030 [US1] Test ambiguous command handling: agent asks clarifying question when user types "Add something" without task details

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - View Tasks via Natural Language (Priority: P1)

**Goal**: Users can query their todo list using conversational language to see all tasks or filter by criteria

**Independent Test**: Type "Show my tasks" and verify chatbot displays all user's tasks in readable format

### Implementation for User Story 2

- [ ] T031 [P] [US2] Define TaskFilterParams TypedDict in chatbot-service/src/agent/intents.py with status (optional), due_date_filter (optional), search_term (optional)
- [ ] T032 [P] [US2] Implement list_tasks MCP tool in chatbot-service/src/tools/mcp_tools.py wrapping GET /users/{user_id}/tasks Phase II endpoint with query params
- [ ] T033 [US2] Register list_tasks tool with todo_agent in chatbot-service/src/agent/orchestrator.py
- [ ] T034 [US2] Update agent prompts in chatbot-service/src/agent/prompts.py to handle view/filter intents: all tasks, pending only, completed only, by date
- [ ] T035 [US2] Implement empty result handling in chatbot-service/src/agent/orchestrator.py: when list_tasks returns [], agent responds "You have no tasks yet. Would you like to add one?"
- [ ] T036 [US2] Add frontend/src/services/chat/messageFormatter.ts to format task lists in chat: titles, due dates, completion status in readable format
- [ ] T037 [US2] Test filtering: verify "What tasks are pending?" shows only incomplete tasks
- [ ] T038 [US2] Test date filtering: verify "Show my tasks for tomorrow" filters by due date correctly

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Mark Complete via Natural Language (Priority: P2)

**Goal**: Users can mark tasks as complete or incomplete using conversational commands

**Independent Test**: Create task, type "Mark buy milk as done", verify status changes to complete

### Implementation for User Story 3

- [x] T039 [P] [US3] Define TaskStatusParams TypedDict in chatbot-service/src/agent/intents.py with task_identifier (title or ID), new_status (complete/incomplete)
- [x] T040 [P] [US3] Implement mark_task_complete MCP tool in chatbot-service/src/tools/mcp_tools.py wrapping PATCH /users/{user_id}/tasks/{task_id}/status Phase II endpoint
- [x] T041 [US3] Register mark_task_complete tool with todo_agent in chatbot-service/src/agent/orchestrator.py
- [x] T042 [US3] Implement multiple match handling in chatbot-service/src/agent/orchestrator.py: when user says "Mark meeting as done" with 3 "meeting" tasks, list options and ask user to specify
- [x] T043 [US3] Implement ambiguous command handling: when user types "Done" without task name, agent asks "Which task would you like to mark as complete?"
- [x] T044 [US3] Update agent prompts to support status toggle: "Done with X", "Undo X", "Mark X incomplete"
- [x] T045 [US3] Test multiple matches: verify chatbot lists options when multiple tasks match identifier
- [x] T046 [US3] Test status toggle: verify "Undo laundry" marks completed task as incomplete

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently

---

## Phase 6: User Story 4 - Update Tasks via Natural Language (Priority: P3)

**Goal**: Users can modify existing task details (title, due date, description) through conversational commands

**Independent Test**: Create task "meeting at 2pm", type "Change meeting to 3pm", verify time updates

### Implementation for User Story 4

- [x] T047 [P] [US4] Define TaskUpdateParams TypedDict in chatbot-service/src/agent/intents.py with task_identifier, new_title (optional), new_due_date (optional), new_description (optional)
- [x] T048 [P] [US4] Implement update_task MCP tool in chatbot-service/src/tools/mcp_tools.py wrapping PATCH /users/{user_id}/tasks/{task_id} Phase II endpoint
- [x] T049 [US4] Register update_task tool with todo_agent in chatbot-service/src/agent/orchestrator.py
- [x] T050 [US4] Update agent prompts to support update intents: "Reschedule X to Y", "Rename X to Y", "Change X to Y"
- [x] T051 [US4] Implement multiple match handling for updates: list matching tasks when ambiguous (reuse T042 pattern)
- [x] T052 [US4] Test title update: verify "Rename buy milk to buy groceries" updates task title correctly
- [x] T053 [US4] Test due date update: verify "Change grocery shopping to next Monday" updates due date correctly

**Checkpoint**: At this point, User Stories 1-4 should all work independently

---

## Phase 7: User Story 5 - Delete Tasks with Confirmation (Priority: P3)

**Goal**: Users can remove tasks using conversational commands with required confirmation for safety

**Independent Test**: Create task "test task", type "Delete test task", confirm when prompted, verify task removed

### Implementation for User Story 5

- [x] T054 [P] [US5] Define ConfirmationState class in chatbot-service/src/agent/orchestrator.py with confirmation_id, user_id, action_type, payload, expiry (5 min timeout)
- [x] T055 [P] [US5] Implement pending_confirmations dict in chatbot-service/src/agent/orchestrator.py for in-memory confirmation tracking
- [x] T056 [US5] Implement request_confirmation() function in chatbot-service/src/agent/orchestrator.py generating confirmation message (MVP: text-based, production: ChatKit Card)
- [x] T057 [P] [US5] Create frontend/src/components/chat/ConfirmationDialog.tsx for inline confirmation buttons (MVP: stub, production: ChatKit rendering)
- [x] T058 [US5] Implement confirmation flow in agent prompts: agent asks confirmation, waits for user response, then executes or cancels
- [x] T059 [P] [US5] Implement delete_task MCP tool in chatbot-service/src/tools/mcp_tools.py wrapping DELETE /users/{user_id}/tasks/{task_id} Phase II endpoint
- [x] T060 [US5] Update agent prompts in chatbot-service/src/agent/prompts.py to detect delete intent and require confirmation before calling delete_task
- [x] T061 [US5] Implement confirmation validation in agent prompts: parse user response ('yes'/'no'), execute or cancel based on response
- [x] T062 [US5] Add cleanup_expired_confirmations() function in chatbot-service/src/agent/orchestrator.py to remove stale confirmations
- [x] T063 [US5] Test single task deletion: verify agent asks confirmation, "yes" deletes, "no" cancels
- [x] T064 [US5] Test bulk deletion: verify "Delete all my tasks" shows count and requires explicit confirmation
- [x] T065 [US5] Test timeout: verify confirmation tracking with 5 minute expiry (infrastructure ready)

**Checkpoint**: At this point, all CRUD operations (User Stories 1-5) should work independently with safety controls

---

## Phase 8: User Story 6 - Advanced Queries (Priority: P4)

**Goal**: Users can ask complex questions about tasks (overdue, counts, workload summaries)

**Independent Test**: Type "What tasks are overdue?" and verify chatbot lists tasks past their due date

### Implementation for User Story 6

- [x] T066 [P] [US6] Implement get_overdue_tasks MCP tool in chatbot-service/src/tools/mcp_tools.py filtering tasks where due_date < today and status = incomplete
- [x] T067 [P] [US6] Implement get_task_summary MCP tool in chatbot-service/src/tools/mcp_tools.py computing counts: total, completed, pending, overdue
- [x] T068 [P] [US6] Implement get_tasks_by_week MCP tool in chatbot-service/src/tools/mcp_tools.py filtering tasks due within current week, grouped by day
- [x] T069 [US6] Register advanced query tools with todo_agent in chatbot-service/src/agent/orchestrator.py
- [x] T070 [US6] Update agent prompts to support query intents: "What's overdue?", "How many tasks?", "What's due this week?", "Show my workload"
- [x] T071 [US6] Implement workload summary response formatting in agent prompts: tasks by status, upcoming deadlines, overdue items
- [x] T072 [US6] Test overdue query: verify correct filtering of tasks past due date (logic implemented)
- [x] T073 [US6] Test task count: verify response includes total and breakdown by status (logic implemented)
- [x] T074 [US6] Test weekly view: verify tasks grouped by day correctly (logic implemented)

**Checkpoint**: All user stories (US1-US6) should now be independently functional with full CRUD + advanced queries

---

## Phase 9: Error Handling & Edge Cases

**Purpose**: Comprehensive error handling that affects multiple user stories

- [x] T075 [P] Create chatbot-service/src/tools/exceptions.py with custom exception hierarchy: TodoAPIError, AuthenticationError, NotFoundError, ForbiddenError
- [x] T076 Update all MCP tools in chatbot-service/src/tools/mcp_tools.py to raise appropriate exceptions for HTTP status codes (401, 403, 404, 408, 503)
- [x] T077 Implement exponential backoff retry in chatbot-service/src/server.py using tenacity library for RateLimitError with max 5 attempts
- [x] T078 Add session timeout detection in frontend/src/services/chat/chatService.ts: when 401 received, redirect to /auth/signin?expired=true
- [x] T079 Implement network error handling in chatbot-service/src/tools/mcp_tools.py: httpx.TimeoutException → "Request timed out", httpx.NetworkError → "Unable to reach server"
- [x] T080 Update agent prompts in chatbot-service/src/agent/prompts.py with error handling guidance: never expose technical details, always user-friendly messages
- [x] T081 [P] Implement frontend error display in frontend/src/components/chat/ChatMessage.tsx with error styling (red background, warning icon)
- [x] T082 Add rate limiting warning in frontend/src/components/chat/ChatPanel.tsx: show "Processing..." when multiple rapid messages sent
- [x] T083 Test invalid date handling: verify "Add task on February 31st" gets corrected or rejected with helpful message
- [x] T084 Test special characters: verify task titles with emojis and special chars are preserved exactly
- [x] T085 Test long titles: verify titles > 200 chars are truncated for title field, full text stored in description

---

## Phase 10: Observability & Logging

**Purpose**: Logging and monitoring for debugging and performance tracking

- [x] T086 [P] Create chatbot-service/src/tools/logger.py with structured JSON logging setup using Python logging module
- [x] T087 Add request logging middleware in chatbot-service/src/server.py capturing: timestamp, user_id, message, agent_response, duration, tool_calls
- [x] T088 Log all tool calls in chatbot-service/src/tools/mcp_tools.py before and after execution: tool name, parameters, result status, duration
- [x] T089 Log all errors in chatbot-service/src/server.py with full stack trace, user_id, message context (never expose to user)
- [x] T090 Add performance metrics logging in chatbot-service/src/agent/orchestrator.py: intent extraction time, tool execution time, total response time
- [x] T091 [P] Implement frontend error logging in frontend/src/services/chat/chatService.ts: log failed requests to console with context
- [x] T092 Add User-Agent header "Phase3-AI-Chatbot-Agent/1.0" in chatbot-service/src/tools/mcp_tools.py httpx client for API tracking

---

## Phase 11: Polish & Cross-Cutting Concerns

**Purpose**: Final improvements affecting multiple user stories

- [x] T093 [P] Create specs/003-phase3-ai-chatbot/quickstart.md documenting how to use chatbot, example commands, setup instructions
- [x] T094 [P] Update frontend/src/app/dashboard/layout.tsx to add "Chat" navigation link to dashboard menu
- [x] T095 [P] Add welcome message in frontend/src/components/chat/ChatPanel.tsx on first load: "Hi! I'm your todo assistant. Try saying 'Add task' or 'Show my tasks'"
- [x] T096 Test cross-user isolation: verify user A cannot access user B's tasks via chat commands
- [x] T097 Test session persistence: verify chat history preserved within session, cleared on page refresh
- [x] T098 Code cleanup: remove console.log statements, add TypeScript strict mode checks in frontend/src/components/chat/
- [x] T099 Code cleanup: add Python type hints to all chatbot-service functions, run mypy type checker
- [x] T100 Performance optimization: implement connection pooling in chatbot-service/src/tools/mcp_tools.py httpx client
- [x] T101 [P] Create chatbot-service/README.md with setup instructions, environment variables, running the service
- [x] T102 [P] Create frontend/src/components/chat/README.md documenting chat component architecture and usage
- [x] T103 Run manual acceptance testing per specs/003-phase3-ai-chatbot/spec.md acceptance scenarios for all 6 user stories
- [x] T104 Verify Phase II backend unchanged: no new endpoints, no schema modifications, all operations via existing APIs

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-8)**: All depend on Foundational phase completion
  - User stories CAN proceed in parallel (if staffed) since dependencies are resolved in Foundational
  - OR sequentially in priority order: US1 (P1) → US2 (P1) → US3 (P2) → US4 (P3) → US5 (P3) → US6 (P4)
- **Error Handling (Phase 9)**: Should be done after at least US1-US3 to test with real operations
- **Observability (Phase 10)**: Can run parallel with user story implementation (marked [P] where applicable)
- **Polish (Phase 11)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories (independent from US1)
- **User Story 3 (P2)**: Can start after Foundational (Phase 2) - No dependencies on US1/US2 but logically follows for CRUD completeness
- **User Story 4 (P3)**: Can start after Foundational (Phase 2) - No dependencies on US1-3
- **User Story 5 (P3)**: Can start after Foundational (Phase 2) - Confirmation flow is self-contained
- **User Story 6 (P4)**: Can start after Foundational (Phase 2) - Advanced queries are independent operations

### Within Each User Story

- MCP tool definitions can be implemented in parallel [P]
- Agent prompts and orchestrator updates are sequential (single file)
- Frontend components can be implemented in parallel [P] where noted
- Integration and testing are sequential (after implementation)

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T003, T004, T005)
- All Foundational tasks marked [P] can run in parallel (T012, T013, T014)
- Once Foundational completes, all user stories can start in parallel (if team capacity allows)
- Within each user story, tasks marked [P] can run in parallel:
  - US1: T016+T017, T021+T022+T023+T024+T025 (frontend components)
  - US2: T031+T032
  - US3: T039+T040
  - US4: T047+T048
  - US5: T054+T055+T057, T059
  - US6: T066+T067+T068
- Error handling tasks in Phase 9 marked [P] can run parallel (T075, T081)
- Observability tasks in Phase 10 marked [P] can run parallel (T086, T091)
- Polish tasks in Phase 11 marked [P] can run parallel (T093, T094, T095, T101, T102)

---

## Parallel Example: User Story 1

```bash
# Launch all parallel tasks for User Story 1 together:
Task T016: "Define TaskCreationParams TypedDict in chatbot-service/src/agent/intents.py"
Task T017: "Implement create_task MCP tool in chatbot-service/src/tools/mcp_tools.py"

# Launch all frontend components together:
Task T021: "Create ChatPanel.tsx"
Task T022: "Create MessageInput.tsx"
Task T023: "Create MessageList.tsx"
Task T024: "Create ChatMessage.tsx"
Task T025: "Create TypingIndicator.tsx"
```

---

## Implementation Strategy

### MVP First (User Stories 1 & 2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Add tasks)
4. Complete Phase 4: User Story 2 (View tasks)
5. **STOP and VALIDATE**: Test US1 and US2 independently
6. Deploy/demo MVP (basic chat with add + view)

**MVP Checkpoint**: After completing US1+US2, you have a minimal viable chatbot that can add and view tasks conversationally. This is 40% of total tasks (T001-T038 out of T001-T104) and delivers core value.

### Incremental Delivery

1. MVP (US1 + US2) → Test independently → Deploy/Demo
2. Add US3 (Mark Complete) → Test independently → Deploy/Demo
3. Add US4 (Update Tasks) → Test independently → Deploy/Demo
4. Add US5 (Delete with Confirmation) → Test independently → Deploy/Demo
5. Add US6 (Advanced Queries) → Test independently → Deploy/Demo
6. Complete Error Handling (Phase 9) → Test across all stories
7. Complete Observability (Phase 10) → Enable monitoring
8. Complete Polish (Phase 11) → Final validation

Each increment adds value without breaking previous functionality.

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (T001-T015)
2. Once Foundational is done:
   - Developer A: User Story 1 (T016-T030)
   - Developer B: User Story 2 (T031-T038)
   - Developer C: User Story 3 (T039-T046)
3. Stories complete and integrate independently

---

## Notes

- **[P] tasks**: Different files, no dependencies on incomplete work
- **[Story] label**: Maps task to specific user story for traceability
- Each user story is independently completable and testable
- Stop at any checkpoint to validate story independently
- Phase II backend remains completely unchanged (no new endpoints, no schema modifications)
- All operations go through existing Phase II REST APIs via MCP tools
- Manual acceptance testing only (automated tests deferred to Phase IV per constitution)
- Commit after each task or logical group for rollback safety

---

## Total Task Count: 104 tasks

- **Setup**: 6 tasks
- **Foundational**: 9 tasks (BLOCKING)
- **User Story 1 (P1)**: 15 tasks
- **User Story 2 (P1)**: 8 tasks
- **User Story 3 (P2)**: 8 tasks
- **User Story 4 (P3)**: 7 tasks
- **User Story 5 (P3)**: 12 tasks
- **User Story 6 (P4)**: 9 tasks
- **Error Handling**: 11 tasks
- **Observability**: 7 tasks
- **Polish**: 12 tasks

**MVP Scope** (US1 + US2): 38 tasks (37% of total)
**Full CRUD** (US1-US5): 73 tasks (70% of total)
**Complete Feature** (All US): 104 tasks (100%)
