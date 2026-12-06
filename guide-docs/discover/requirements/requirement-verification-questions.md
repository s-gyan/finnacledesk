# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When checking for staff IDs in the guard, should we:
- **A) Match only the exact pattern E### (letter E followed by exactly 3 digits)** ✓ Recommended
- B) Match any pattern like ABC123 (any letter(s) followed by digits)
- C) Match only uppercase (E012) and not lowercase (e012)
- D) Other (please describe)

**Reason:** The examples given show E012/e012 format. Option A is specific to the FinWorks ID scheme and handles both cases.

[Answer]:The letter E, in capitals or not, followed by three or four digits, as a whole word

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's claims with E013's"), should we:
- **A) Refuse if ANY ID mentioned is not the asker's** ✓ Recommended
- B) Refuse only if ALL IDs are different from the asker's
- C) Allow it since it's a comparison
- D) Other (please describe)

**Reason:** The guardrail says "names a staff ID other than the asker's," suggesting any unauthorized ID should trigger refusal.

[Answer]:Refuse if ANY ID mentioned is not the asker's

## Question 3: LangGraph routing after MAX_AI_CALLS
When the agent reaches 4 AI calls without getting a final answer, should we:
- **A) Stop immediately and return whatever we have (possibly empty reply)** ✓ Recommended
- B) Force one more call to get an answer
- C) Return a fallback message
- D) Other (please describe)

**Reason:** The rule is "stop after 4 AI calls," not "stop after getting an answer or 4 calls," so we enforce the hard limit.

[Answer]:Stop immediately and return whatever we have (possibly empty reply

## Question 4: State structure for the agent
The agent's state dict should contain:
- **A) conversation (list of Content), tools (list), asker_id (str), reply (str), steps (list), counters (dict), tool_results (list)** ✓ Recommended
- B) Only the conversation and reply
- C) Everything in a single "agent_state" nested dict
- D) Other (please describe)

**Reason:** We need to track the conversation for Gemini, accumulate steps/tokens/results for the return value, and track the AI call count for the limit.

[Answer]:conversation (list of Content), tools (list), asker_id (str), reply (str), steps (list), counters (dict), tool_results (list)

## Question 5: Tool call error handling
When a tool call fails (returns an error), should the agent:
- **A) Pass the error back to Gemini as a function response and let it decide next steps** ✓ Recommended
- B) Stop the agent immediately
- C) Skip the tool and try another one
- D) Other (please describe)

**Reason:** Gemini can handle tool errors gracefully and may try a different approach. The test suite uses FakeModel so errors may not occur, but real tools can fail.

[Answer]:Pass the error back to Gemini as a function response and let it decide next steps

## Question 6: Refusal message format
The guard's refusal should:
- **A) Use plain employee-friendly language (e.g., "You can only view your own claims")** ✓ Recommended
- B) Use technical language with security codes
- C) Not explain why, just say "Request denied"
- D) Other (please describe)

**Reason:** The desk is employee-facing, and the prompt says "in plain words for the employee."

[Answer]:Use plain employee-friendly language (e.g., "You can only view your own claims")

---

## Assumptions

1. **LangGraph version 1.2.16** is correct as pinned - will verify against PyPI if issues arise.
2. **The MCP server** is already running and functional from Module 2 and 3a.
3. **The given helper functions** (call_model, call_tool, tool_reply, ai_step, tool_step) work correctly as documented.
4. **State changes in edges are ignored** by LangGraph, so all state mutations happen in node functions only.
5. **The conversation starts** with the user's text message as the first Content object.
6. **Tool results** are collected in the state for citation processing that happens in handler.py (Module 2).
