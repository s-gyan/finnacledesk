# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py` - Privacy Guard
**Current state:** Empty `refusal_for()` function with NotImplementedError.

**Changes:**
- Add regex pattern to match staff IDs: `r'\b[eE]\d{3,4}\b'` (letter E, case-insensitive, then 3-4 digits, as whole word)
- Find all staff IDs in the message text using `re.findall()`
- Compare each found ID (normalized to uppercase) against the asker's ID
- If any ID differs from the asker's, return `{"title": "...", "reason": "..."}` with employee-friendly language
- If no other IDs found, return `None`

**Why this order:** The guard must work before the agent exists, so we implement it first.

### 2. `agent.py` - LangGraph Agent
**Current state:** Empty `answer()` function with NotImplementedError.

**Changes:**
- Import LangGraph: `StateGraph`, `END`
- Import model_tools helpers: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define the state TypedDict with keys: conversation, tools, session, asker_id, reply, steps, counters (ai_calls, input_tokens, output_tokens, total_tokens), tool_results
- Create `model_step(state)`: calls `call_model()`, updates conversation with the returned content, increments ai_calls counter, adds tokens, appends ai_step, extracts reply text
- Create `tool_step(state)`: iterates through tool_calls from the last model reply, calls each via `call_tool()`, collects results and errors, appends tool_step for each, adds tool_results, appends tool_reply message to conversation
- Create `should_continue(state)` routing function: returns "tools" if the last message has tool_calls and ai_calls < 4, else returns `END`
- Build the StateGraph: add nodes for model_step and tool_step, set entry point to model_step, add conditional edge from model_step to should_continue, add edge from tool_step back to model_step
- Compile and invoke the graph with initial state
- Return the final state as a dict with reply, steps, ai_calls, tokens, tool_results

**Why this order:** The agent depends on understanding the state flow and LangGraph structure. We implement it after the simpler guard.

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module3b.py` already covers all scenarios:
- Guard refuses other employee IDs
- Guard allows own ID or no ID  
- Refused messages make no AI calls
- Agent calls tools then answers
- Steps in correct order
- Token counting
- 4-call limit enforcement
- Two messages through chat route

**Manual testing via ask.py:**
1. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
2. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
3. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls

## What We Will NOT Do

- **Conversation memory**: Not storing history across messages (full build feature)
- **Clarifying questions**: Agent doesn't ask the employee for more information (full build)
- **YAML allow-list**: Not implementing authorized exceptions for HR/managers (full build)
- **New test file**: The locked tests are sufficient; not adding extras unless a gap is found
- **Modifying given files**: handler.py, model_tools.py, mcp_runtime.py, test_module3b.py stay unchanged
- **Changing pyproject.toml**: LangGraph stays at 1.2.16 as pinned

## Order of Work

1. Implement `guard.refusal_for()` in guard.py
2. Implement `agent.answer()` in agent.py with LangGraph StateGraph
3. Run `uv run pytest tests/test_module3b.py`
4. Run the three ask.py manual tests
5. Run `uv run check.py`
6. Verify all checklist items pass
