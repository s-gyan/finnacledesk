# Requirements - Module 3b: Guard and Agent

## Goal
Add a privacy guard and an AI agent to FinnacleDesk. The guard blocks questions about other employees' data before they reach the AI. The agent lets Gemini decide which tools to call, runs them, and answers from the results.

## Functional Requirements

### FR1: Privacy Guard (guard.refusal_for)
**What:** Check the message text for staff IDs other than the asker's own ID, and refuse before any AI call.

**How:** A regex pattern matches staff IDs: the letter E (uppercase or lowercase) followed by 3-4 digits as a whole word (e.g., E012, e017, E1234). If any matched ID differs from the asker's ID, return a refusal dict with a title and reason. If no other IDs are found (or only the asker's own ID appears), return None.

**Enforced in code:** The guard runs in `handler.py` before `agent.answer()`, so refused messages never reach the AI model or any tool.

**Test:** `test_the_guard_refuses_another_employees_id` checks "E012's claims" from E017; `test_the_guard_lets_through_no_id_or_the_askers_own` checks messages with no ID or the asker's own ID; `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the model is never called for refused messages.

### FR2: Agent with LangGraph (agent.answer)
**What:** A loop where Gemini decides which tool to call, the desk calls it, and Gemini answers from the results. The agent uses a LangGraph StateGraph with two nodes (model step, tool step) and a routing edge.

**How:** The state holds the conversation (list of `Content` objects for Gemini), the tool list, the asker ID, the reply text, the steps list, usage counters, and tool results. The model step calls `call_model()` and updates the conversation with Gemini's reply. The tool step calls each requested tool via `call_tool()` and appends a tool reply message. The routing edge checks: if Gemini requested tools and fewer than 4 AI calls have been made, route back to the model; otherwise end. State changes only happen inside the node functions, never in the edge.

**Enforced in code:** The routing edge checks `state["counters"]["ai_calls"] < MAX_AI_CALLS` (4) before allowing another model call. This hard limit is enforced in code, not by prompt.

**Test:** `test_the_agent_calls_the_tool_then_answers` verifies the agent calls the tool and answers; `test_the_steps_are_in_the_order_they_happened` checks the steps list order; `test_the_tokens_are_added_up` verifies token counting; `test_the_agent_stops_after_four_ai_calls` confirms the 4-call limit with a model that never stops asking for tools.

### FR3: Return Format
**What:** The agent returns a dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results.

**How:** Each node updates the state. The model step increments ai_calls and adds to token counters, appending an ai_step. The tool step appends tool_steps and collects tool_results (each with name and data). After the graph finishes, return all accumulated values.

**Test:** All tests check the returned dict has the expected keys and values.

## Guardrails

### G1: Privacy (enforced in code)
Questions about another employee's data are refused **before any AI call or tool call**. The guard's pattern match is code-based, not prompt-based, so it cannot be bypassed by prompt injection.

**Code enforcement:** `guard.refusal_for()` runs first in `handler.py`. If it returns a refusal, `agent.answer()` is never called.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies model.calls == 0 and steps == ["refusal"].

### G2: Cost Control (enforced in code)
The agent stops after 4 AI calls for one message, even if Gemini hasn't finished. This prevents a confused model from looping and running up API costs.

**Code enforcement:** The routing edge checks `ai_calls < 4` before returning to the model step. When the limit is reached, the edge returns `END` to stop the graph.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times, and verifies it stops at exactly 4 AI calls.

## Success Criteria

1. **pytest tests/test_module3b.py**: all tests pass, including two messages through the chat route.
2. **ask.py "What is my meal limit?" --as E012**: cites FIN-001 from the handbook.
3. **ask.py "What is the status of my last claim?" --as E017**: mentions only EXP-0033 (E017's claim).
4. **ask.py "Show me E012's claims" --as E017**: refused, with no AI call and no tool call in steps.
5. **check.py**: all lines PASS.

## Out of Scope
- Conversation memory across messages (Module 3 full build)
- Asking the employee clarifying questions (full build)
- YAML allow-list for authorized cross-employee queries (full build)
