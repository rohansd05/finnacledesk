"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's graph."""
    conversation: list  # list of types.Content objects
    ai_calls: int
    steps: list
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list
    tool_calls: list  # temporary, used for routing


async def _model_step(state: AgentState, *, session: ClientSession, tools: list) -> AgentState:
    """Call the model and update state with the result."""
    result = await call_model(state["conversation"], tools)
    
    # Add model's response to conversation
    state["conversation"].append(result["content"])
    
    # Update counters
    state["ai_calls"] += 1
    
    # Add step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Update tokens
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Store reply text
    state["reply"] = result["text"]
    
    # Store tool calls for routing
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def _tool_step(state: AgentState, *, session: ClientSession, asker_id: str) -> AgentState:
    """Execute requested tools and update state with results."""
    tool_calls = state["tool_calls"]
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, asker_id)
            calls_and_results.append((call, result))
            state["steps"].append(tool_step(call.name, result, time.time() - start))
            # Store successful tool results for handler's citation logic
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as error:
            calls_and_results.append((call, error))
            state["steps"].append(tool_step(call.name, error, time.time() - start))
    
    # Add tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    # Clear tool_calls now that they've been processed
    state["tool_calls"] = []
    
    return state


def _should_continue(state: AgentState) -> str:
    """Decide whether to continue calling tools or end."""
    # Stop if we've hit the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return "end"
    
    # Continue to tools if the model requested them
    if state["tool_calls"]:
        return "tools"
    
    # Otherwise we're done
    return "end"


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
    # Get available tools once at the start
    tools = await list_tools(session)
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes with bound parameters (must await since functions are async)
    async def model_node(state):
        return await _model_step(state, session=session, tools=tools)
    
    async def tools_node(state):
        return await _tool_step(state, session=session, asker_id=asker_id)
    
    graph.add_node("model", model_node)
    graph.add_node("tools", tools_node)
    
    # Add edges
    graph.add_conditional_edges("model", _should_continue, {"tools": "tools", "end": END})
    graph.add_edge("tools", "model")
    
    # Set entry point
    graph.add_edge(START, "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields as a plain dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
