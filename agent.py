"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the LangGraph agent."""
    conversation: list  # list of types.Content objects for Gemini
    tools: list  # list of tool dicts from list_tools()
    session: ClientSession  # MCP session for calling tools
    asker_id: str  # employee ID of the person asking
    reply: str  # the final text reply from the model
    steps: list  # "What I did" steps for the UI
    counters: dict  # ai_calls, input_tokens, output_tokens, total_tokens
    tool_results: list  # list of {"name": tool name, "data": result}


async def model_step(state: AgentState) -> AgentState:
    """Call Gemini and update the conversation with its reply."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append Gemini's reply to the conversation
    state["conversation"].append(result["content"])
    
    # Update counters
    state["counters"]["ai_calls"] += 1
    state["counters"]["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["counters"]["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["counters"]["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Update reply text (may be empty if model only requested tools)
    state["reply"] = result["text"]
    
    # Add AI step to steps list
    state["steps"].append(ai_step(state["counters"]["ai_calls"], result))
    
    return state


async def tools_node(state: AgentState) -> AgentState:
    """Call the requested tools and add their results to the conversation."""
    # Get tool calls from the last model message
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            seconds = round(time.time() - start, 2)
            calls_and_results.append((call, result))
            state["steps"].append(tool_step(call.name, result, seconds))
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as e:
            seconds = round(time.time() - start, 2)
            calls_and_results.append((call, e))
            state["steps"].append(tool_step(call.name, e, seconds))
    
    # Create tool reply message for Gemini
    tool_reply_message = tool_reply(calls_and_results)
    state["conversation"].append(tool_reply_message)
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to continue to tools or end the conversation."""
    # Check if we've hit the AI call limit
    if state["counters"]["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the last message has tool calls
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts if hasattr(part, 'function_call'))
    
    if has_tool_calls:
        return "tools"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the tool list from the MCP server
    tools = await list_tools(session)
    
    # Create initial conversation with the user's message
    initial_conversation = [types.Content(role="user", parts=[types.Part(text=text)])]
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": initial_conversation,
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
        "reply": "",
        "steps": [],
        "counters": {
            "ai_calls": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
        },
        "tool_results": [],
    }
    
    # Build the StateGraph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_node)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add edges
    graph.add_conditional_edges("model", should_continue)
    graph.add_edge("tools", "model")
    
    # Compile and invoke
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["counters"]["ai_calls"],
        "input_tokens": final_state["counters"]["input_tokens"],
        "output_tokens": final_state["counters"]["output_tokens"],
        "total_tokens": final_state["counters"]["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
