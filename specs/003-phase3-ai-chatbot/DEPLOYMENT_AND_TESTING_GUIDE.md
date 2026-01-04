# Phase III Deployment and Testing Guide

**Date**: 2026-01-01
**Status**: Ready for Deployment
**Prerequisites**: Phase II backend, OpenAI API key

---

## Pre-Deployment Checklist

### 1. Phase II Backend Status

**Required**: Phase II full-stack application must be running

```bash
# Check Phase II backend health
curl http://localhost:8000/health

# Expected response:
# {"status": "healthy"}
```

**If not running**:
```bash
# Navigate to Phase II backend directory
cd path/to/phase2/backend

# Start Phase II backend (example - adjust based on your setup)
npm run dev  # or python -m uvicorn main:app --reload
```

### 2. OpenAI API Key Configuration

**Required**: Valid OpenAI API key with GPT-4o access

```bash
# Navigate to chatbot-service directory
cd chatbot-service

# Create .env file from example
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-proj-your-actual-key-here
```

**Important**: Replace `sk-your-openai-api-key-here` with your actual OpenAI API key

### 3. Chatbot Service Dependencies

**Required**: Python 3.11+ and virtual environment

```bash
# From chatbot-service directory
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
pip list | grep -E "openai-agents|mcp|fastapi|httpx|tenacity"
```

**Expected packages**:
- `openai-agents>=0.6.4`
- `mcp>=1.25.0`
- `fastapi>=0.109.0`
- `httpx>=0.27.0`
- `tenacity>=8.2.0`
- `uvicorn[standard]>=0.27.0`
- `pydantic-settings>=2.0.0`

### 4. Frontend Configuration

**Required**: Node.js 16+ and Next.js 16+

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies (if not already done)
npm install

# Verify .env.local has chatbot service URL
# NEXT_PUBLIC_CHATBOT_SERVICE_URL=http://localhost:8001
```

---

## Deployment Steps

### Step 1: Start Phase II Backend

```bash
# Terminal 1: Phase II Backend
cd path/to/phase2/backend
npm run dev  # or appropriate start command

# Verify it's running
curl http://localhost:8000/health
```

**Expected**: Backend responds on port 8000

### Step 2: Start Chatbot Service

```bash
# Terminal 2: Chatbot Service
cd chatbot-service

# Activate virtual environment
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Start chatbot service
uvicorn src.server:app --reload --port 8001

# You should see:
# INFO:     Uvicorn running on http://0.0.0.0:8001
# INFO:     Application startup complete.
```

**Verify chatbot service**:
```bash
# New terminal
curl http://localhost:8001/health

# Expected response:
# {"status":"healthy","service":"chatbot-service","version":"0.1.0"}
```

### Step 3: Start Frontend

```bash
# Terminal 3: Frontend
cd frontend
npm run dev

# You should see:
# ✓ Ready in 2s
# ○ Local:   http://localhost:3000
```

**Verify frontend**:
- Open browser: `http://localhost:3000`
- Sign in to your account
- Navigate to Chat page

---

## Manual Acceptance Testing

### Test Suite Overview

- **24 acceptance scenarios** (4 per user story)
- **11 edge case scenarios**
- **Total**: 35 test scenarios

### User Story 1: Add Tasks (4 tests)

#### Test 1.1: Basic Task Creation
```
Action: Type "Add buy milk tomorrow"
Expected:
- Agent responds: "I've added 'buy milk' to your tasks for tomorrow."
- Verify in Phase II UI: Task "buy milk" exists with due date = tomorrow
Result: ✓ PASS / ✗ FAIL
```

#### Test 1.2: Task with Time
```
Action: Type "Create meeting on Friday at 2pm"
Expected:
- Agent responds with confirmation including date and time
- Task created with due_date = Friday 2:00 PM
Result: ✓ PASS / ✗ FAIL
```

#### Test 1.3: Task with Description
```
Action: Type "Add review PR with description 'Check authentication changes'"
Expected:
- Task created with title "review PR"
- Description field contains "Check authentication changes"
Result: ✓ PASS / ✗ FAIL
```

#### Test 1.4: Ambiguous Command
```
Action: Type "Add"
Expected:
- Agent asks: "What would you like to add to your todo list?"
- No task created yet
Result: ✓ PASS / ✗ FAIL
```

---

### User Story 2: View Tasks (4 tests)

#### Test 2.1: View All Tasks
```
Setup: Create 3 tasks (2 pending, 1 complete)
Action: Type "Show my tasks"
Expected:
- Agent lists all 3 tasks
- Shows completion status (✓ for complete, ○ for pending)
- Displays due dates
Result: ✓ PASS / ✗ FAIL
```

#### Test 2.2: Filter by Status
```
Action: Type "Show pending tasks"
Expected:
- Agent lists only incomplete tasks
- Complete tasks not shown
Result: ✓ PASS / ✗ FAIL
```

#### Test 2.3: Filter by Date
```
Action: Type "What's due tomorrow?"
Expected:
- Agent lists only tasks with due_date = tomorrow
- Other tasks not shown
Result: ✓ PASS / ✗ FAIL
```

#### Test 2.4: Empty List
```
Setup: Delete all tasks
Action: Type "Show my tasks"
Expected:
- Agent responds: "You don't have any tasks yet. Would you like to add one?"
Result: ✓ PASS / ✗ FAIL
```

---

### User Story 3: Mark Complete (4 tests)

#### Test 3.1: Mark Task Complete
```
Setup: Create task "buy milk"
Action: Type "Done with buy milk"
Expected:
- Agent confirms: "I've marked 'buy milk' as complete."
- Verify in Phase II UI: Task status = complete
Result: ✓ PASS / ✗ FAIL
```

#### Test 3.2: Multiple Matches
```
Setup: Create 3 tasks with "meeting" in title
Action: Type "Mark meeting as done"
Expected:
- Agent lists all 3 matching tasks with IDs
- Agent asks: "Which one would you like to mark as complete?"
Result: ✓ PASS / ✗ FAIL
```

#### Test 3.3: Undo Complete
```
Setup: Mark task "laundry" as complete
Action: Type "Undo laundry"
Expected:
- Agent confirms: "I've marked 'laundry' as incomplete."
- Verify in Phase II UI: Task status = incomplete
Result: ✓ PASS / ✗ FAIL
```

#### Test 3.4: Ambiguous Command
```
Action: Type "Done"
Expected:
- Agent asks: "Which task would you like to mark as complete?"
Result: ✓ PASS / ✗ FAIL
```

---

### User Story 4: Update Tasks (4 tests)

#### Test 4.1: Rename Task
```
Setup: Create task "buy milk"
Action: Type "Rename buy milk to buy groceries"
Expected:
- Agent confirms: "I've renamed 'buy milk' to 'buy groceries'."
- Verify in Phase II UI: Task title = "buy groceries"
Result: ✓ PASS / ✗ FAIL
```

#### Test 4.2: Reschedule Task
```
Setup: Create task "meeting" due Monday
Action: Type "Reschedule meeting to Friday"
Expected:
- Agent confirms: "I've rescheduled 'meeting' to Friday."
- Verify in Phase II UI: Due date = Friday
Result: ✓ PASS / ✗ FAIL
```

#### Test 4.3: Update Description
```
Setup: Create task "review PR"
Action: Type "Update review PR description to 'Check auth and tests'"
Expected:
- Agent confirms description updated
- Verify in Phase II UI: Description contains new text
Result: ✓ PASS / ✗ FAIL
```

#### Test 4.4: Multiple Matches
```
Setup: Create 2 tasks with "call" in title
Action: Type "Rename call to phone"
Expected:
- Agent lists both matching tasks
- Agent asks for clarification
Result: ✓ PASS / ✗ FAIL
```

---

### User Story 5: Delete with Confirmation (4 tests)

#### Test 5.1: Delete with Confirmation
```
Setup: Create task "test task"
Action: Type "Delete test task"
Expected: Agent asks for confirmation with warning message
Action: Type "yes"
Expected:
- Agent confirms: "Task 'test task' has been deleted."
- Verify in Phase II UI: Task no longer exists
Result: ✓ PASS / ✗ FAIL
```

#### Test 5.2: Cancel Deletion
```
Setup: Create task "important task"
Action: Type "Delete important task"
Expected: Agent asks for confirmation
Action: Type "no"
Expected:
- Agent confirms: "Deletion cancelled. Task 'important task' is still in your list."
- Verify in Phase II UI: Task still exists
Result: ✓ PASS / ✗ FAIL
```

#### Test 5.3: Bulk Delete
```
Setup: Create 5 tasks
Action: Type "Delete all my tasks"
Expected:
- Agent warns: "This will delete 5 tasks. Type 'confirm delete all' to proceed."
- Agent requires explicit confirmation phrase
Result: ✓ PASS / ✗ FAIL
```

#### Test 5.4: Confirmation Timeout
```
Action: Type "Delete some task"
Expected: Agent asks for confirmation
Action: Wait 6 minutes (beyond 5-minute timeout)
Action: Type "yes"
Expected: Agent responds that confirmation expired
Result: ✓ PASS / ✗ FAIL
```

---

### User Story 6: Advanced Queries (4 tests)

#### Test 6.1: Overdue Tasks
```
Setup: Create 2 tasks with due_date in the past, 1 with future date
Action: Type "What's overdue?"
Expected:
- Agent shows: "⚠️ You have 2 overdue tasks:"
- Lists only the 2 past-due tasks
- Does not include future task
Result: ✓ PASS / ✗ FAIL
```

#### Test 6.2: Task Count
```
Setup: 8 tasks total (3 complete, 5 pending, 2 overdue)
Action: Type "How many tasks do I have?"
Expected:
- Agent responds: "You have 8 tasks: 3 completed, 5 pending, 2 overdue"
Result: ✓ PASS / ✗ FAIL
```

#### Test 6.3: Weekly View
```
Setup: Create tasks for different days this week
Action: Type "What's due this week?"
Expected:
- Agent groups tasks by day name (Monday, Tuesday, etc.)
- Only shows tasks due within current week
- Tasks due next week not included
Result: ✓ PASS / ✗ FAIL
```

#### Test 6.4: Workload Summary
```
Action: Type "Show my workload"
Expected:
- Agent provides comprehensive overview:
  - Total task count
  - Completed/pending breakdown
  - Overdue tasks with ⚠️ emphasis
  - Upcoming deadlines
Result: ✓ PASS / ✗ FAIL
```

---

## Edge Case Testing

### Edge Case 1: Invalid Dates
```
Action: Type "Add task on February 31st"
Expected:
- Agent responds with helpful suggestion
- "February 31st isn't valid - did you mean February 28th or March 1st?"
Result: ✓ PASS / ✗ FAIL
```

### Edge Case 2: Special Characters
```
Action: Type "Add 🎉 party planning 🎈"
Expected:
- Task created with emojis preserved exactly
- Title = "🎉 party planning 🎈"
Result: ✓ PASS / ✗ FAIL
```

### Edge Case 3: Long Titles
```
Action: Type "Add" + (250 character title)
Expected:
- Title truncated to 200 chars
- Remaining 50 chars moved to description
- Agent confirms truncation
Result: ✓ PASS / ✗ FAIL
```

### Edge Case 4: Cross-User Isolation
```
Setup: Two users logged in (different browsers/sessions)
Action: User A creates task "private task"
Action: User B types "Show my tasks"
Expected:
- User B does not see User A's task
- Complete isolation verified
Result: ✓ PASS / ✗ FAIL
```

### Edge Case 5: Session Expiry
```
Setup: Let JWT token expire (or invalidate manually)
Action: Type any chat message
Expected:
- Frontend detects 401 error
- User redirected to /auth/signin?expired=true
- Friendly message shown
Result: ✓ PASS / ✗ FAIL
```

### Edge Case 6: Network Failure
```
Setup: Stop Phase II backend mid-conversation
Action: Type "Show my tasks"
Expected:
- Agent responds: "I'm having trouble connecting right now. Please try again in a moment."
- No technical error exposed
Result: ✓ PASS / ✗ FAIL
```

### Edge Case 7: Rate Limiting
```
Setup: Send many rapid requests to trigger OpenAI rate limit
Expected:
- Exponential backoff retry kicks in (max 5 attempts)
- If all retries fail: "I'm experiencing high demand. Please try again in a moment."
Result: ✓ PASS / ✗ FAIL
```

### Edge Case 8: Empty Task Title
```
Action: Type "Add   " (only spaces)
Expected:
- Agent responds: "Task title cannot be empty"
- No task created
Result: ✓ PASS / ✗ FAIL
```

### Edge Case 9: Duplicate Task Names
```
Setup: Create task "meeting"
Action: Type "Add meeting"
Expected:
- New task created (duplicates allowed)
- Both tasks have different IDs
Result: ✓ PASS / ✗ FAIL
```

### Edge Case 10: Malformed Input
```
Action: Type random characters "asdfghjkl;'"
Expected:
- Agent asks for clarification
- No error crash
Result: ✓ PASS / ✗ FAIL
```

### Edge Case 11: Concurrent Requests
```
Setup: Send multiple chat messages simultaneously
Expected:
- All requests processed independently
- No race conditions
- All responses accurate
Result: ✓ PASS / ✗ FAIL
```

---

## Test Results Summary

### Completion Tracking

**User Story Tests**:
- US1 (Add): __ / 4 passed
- US2 (View): __ / 4 passed
- US3 (Complete): __ / 4 passed
- US4 (Update): __ / 4 passed
- US5 (Delete): __ / 4 passed
- US6 (Advanced): __ / 4 passed

**Edge Cases**: __ / 11 passed

**Total**: __ / 35 tests passed (__ %)

### Severity Classification

**Critical Issues** (blocks deployment):
- None expected

**High Priority** (should fix before deployment):
- List any high priority issues found

**Medium Priority** (can deploy with workarounds):
- List any medium priority issues found

**Low Priority** (can fix post-deployment):
- List any low priority issues found

---

## Performance Metrics

### Response Times (measure during testing)

| Operation | Target | Actual | Status |
|-----------|--------|--------|--------|
| Task creation | <10s | __ s | ✓ / ✗ |
| Task viewing | <3s | __ s | ✓ / ✗ |
| Status toggle | <3s | __ s | ✓ / ✗ |
| Task update | <5s | __ s | ✓ / ✗ |
| Task delete | <5s | __ s | ✓ / ✗ |
| Advanced query | <5s | __ s | ✓ / ✗ |

### Resource Usage

**Chatbot Service**:
- Memory usage: __ MB
- CPU usage: __ %
- OpenAI API calls: __ requests

**Frontend**:
- Initial load time: __ s
- Chat interface render: __ s

---

## Troubleshooting Common Issues

### Issue: Chatbot service won't start

**Symptom**: `uvicorn` fails to start

**Solutions**:
1. Check Python version: `python --version` (need 3.11+)
2. Verify dependencies: `pip list | grep openai-agents`
3. Check .env file exists and has valid OPENAI_API_KEY
4. Check port 8001 is not in use: `netstat -an | grep 8001`

### Issue: "Session expired" immediately

**Symptom**: Every message returns 401 error

**Solutions**:
1. Verify Phase II backend is running and healthy
2. Check JWT is being generated correctly by Phase II auth
3. Verify X-JWT-Token header is being passed from frontend
4. Check agent service logs for auth errors

### Issue: "I'm having trouble connecting"

**Symptom**: Agent can't reach Phase II backend

**Solutions**:
1. Verify Phase II backend is running: `curl http://localhost:8000/health`
2. Check PHASE2_API_URL in .env matches actual backend URL
3. Check firewall/network rules
4. Review agent service logs for network errors

### Issue: Chatbot doesn't understand commands

**Symptom**: Chatbot responds with confusion to clear commands

**Solutions**:
1. Verify OpenAI API key is valid
2. Check OpenAI model is gpt-4o (not older model)
3. Review agent service logs for OpenAI API errors
4. Check for rate limiting issues

---

## Deployment Sign-Off

### Pre-Deployment Checklist

- [ ] Phase II backend healthy and responsive
- [ ] OpenAI API key configured and valid
- [ ] Chatbot service dependencies installed
- [ ] All services start successfully
- [ ] Health checks pass for all services
- [ ] JWT authentication flow working

### Testing Sign-Off

- [ ] All 24 acceptance scenarios executed
- [ ] All 11 edge cases tested
- [ ] Performance metrics meet targets
- [ ] No critical issues found
- [ ] High priority issues resolved or documented

### Documentation Sign-Off

- [ ] Quickstart guide updated
- [ ] README files complete
- [ ] Deployment guide reviewed
- [ ] Troubleshooting guide validated

### Production Readiness

- [ ] All services configured for production
- [ ] Monitoring and alerting set up
- [ ] Log aggregation configured
- [ ] Backup and recovery plan in place
- [ ] Rollback procedure documented

---

## Deployment Status

**Current Status**: ⏳ **AWAITING DEPLOYMENT**

**Required Actions**:
1. Configure OpenAI API key in chatbot-service/.env
2. Start Phase II backend (if not running)
3. Start chatbot service
4. Start frontend
5. Execute test scenarios
6. Document test results

**Deployment Team**: [Your Name]
**Test Date**: [Date]
**Sign-Off**: [Signature]

---

## Next Steps After Testing

1. **If all tests pass**:
   - Mark Phase III as production-ready
   - Plan user onboarding and training
   - Monitor usage and performance
   - Gather user feedback for SC-010

2. **If issues found**:
   - Document all issues with severity
   - Create action items for fixes
   - Retest after fixes applied
   - Re-run full test suite

3. **Post-Deployment**:
   - Monitor logs for errors
   - Track OpenAI API usage and costs
   - Measure user engagement
   - Plan Phase IV (database persistence) or Phase V (distributed architecture)

---

**Document Version**: 1.0.0
**Last Updated**: 2026-01-01
**Status**: Ready for Testing
