# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regex pattern matching
- [x] Define the staff ID regex pattern: `r'\b[eE]\d{3,4}\b'` (matches E012, e012, E1234, etc. as whole words)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Normalize the asker_id to uppercase for comparison
- [x] Loop through each found ID, normalize to uppercase, and check if it differs from the asker's ID
- [x] If any unauthorized ID is found, return `{"title": "Access restricted", "reason": "You can only view your own expense claims and information."}`
- [x] If no unauthorized IDs are found, return `None`

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from `typing` for state type definition
- [x] Import `StateGraph`, `END` from `langgraph.graph`
- [x] Import `ClientSession` from `mcp`
- [x] Import `types` from `google.genai`
- [x] Import all helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

## Step 3: Define the state structure in agent.py
- [x] Create `AgentState` TypedDict with keys:
  - `conversation`: list (of types.Content objects)
  - `tools`: list (of tool dicts)
  - `session`: ClientSession
  - `asker_id`: str
  - `reply`: str
  - `steps`: list (of step dicts)
  - `counters`: dict (with ai_calls, input_tokens, output_tokens, total_tokens)
  - `tool_results`: list (of tool result dicts)

## Step 4: Implement model_step() function in agent.py
- [x] Extract conversation and tools from state
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Append the returned content to state["conversation"]
- [x] Increment state["counters"]["ai_calls"] by 1
- [x] Add returned tokens to state["counters"]["input_tokens"], "output_tokens", "total_tokens"
- [x] Extract the text reply and update state["reply"]
- [x] Append `ai_step(state["counters"]["ai_calls"], result)` to state["steps"]
- [x] Return the updated state

## Step 5: Implement tool_step() function in agent.py
- [x] Get the tool_calls from the last model message in conversation
- [x] Create an empty list for calls_and_results
- [x] For each tool_call:
  - [x] Call `await call_tool(state["session"], call.name, call.args, state["asker_id"])` and time it
  - [x] Catch any exceptions and store them as the result
  - [x] Append (call, result) to calls_and_results
  - [x] Append `tool_step(call.name, result, seconds)` to state["steps"]
  - [x] If result is not an exception, append `{"name": call.name, "data": result}` to state["tool_results"]
- [x] Create tool reply message using `tool_reply(calls_and_results)`
- [x] Append the tool reply message to state["conversation"]
- [x] Return the updated state

## Step 6: Implement should_continue() routing function in agent.py
- [x] Check if state["counters"]["ai_calls"] >= MAX_AI_CALLS (4)
- [x] If limit reached, return END
- [x] Get the last message from state["conversation"]
- [x] Check if it has tool_calls (look for parts with function_call)
- [x] If tool_calls exist, return "tools"
- [x] Otherwise return END

## Step 7: Implement answer() function in agent.py
- [x] Make answer() an async function
- [x] Call `await list_tools(session)` to get the tool list
- [x] Create initial conversation with the user's message: `[types.Content(role="user", parts=[types.Part(text=text)])]`
- [x] Create initial state dict with all required keys, counters initialized to 0, empty lists for steps and tool_results
- [x] Create StateGraph with AgentState
- [x] Add "model" node with model_step function
- [x] Add "tools" node with tool_step function
- [x] Set entry point to "model"
- [x] Add conditional edge from "model" using should_continue
- [x] Add edge from "tools" back to "model"
- [x] Compile the graph
- [x] Invoke the graph with initial state: `final_state = await graph.ainvoke(initial_state)`
- [x] Return dict with: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results (extracted from final_state)

## Step 8: Run tests
- [x] Run `uv run pytest tests/test_module3b.py` and verify all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify EXP-0033 is mentioned
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls
- [x] Run `uv run check.py` and verify all checks pass
