# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module for regex pattern matching
- [x] Define the staff ID pattern: `\b[Ee]\d{3,4}\b` (matches E012, e012, E033, etc.)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Normalize both the found IDs and the asker_id to uppercase for comparison
- [x] Check if any found ID differs from the asker's normalized ID
- [x] If a different ID is found, return a dict with polite title and reason
- [x] Otherwise return None

## Step 2: Import required modules for agent.py
- [x] Import `TypedDict` from `typing` for state schema
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `types` from `google.genai` for Content objects
- [x] Import model_tools functions: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `ClientSession` from `mcp`

## Step 3: Define the state schema
- [x] Create a TypedDict class named `AgentState` with fields:
  - `conversation`: list (will hold types.Content objects)
  - `ai_calls`: int
  - `steps`: list
  - `reply`: str
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list
  - `tool_calls`: list (temporary field for routing)

## Step 4: Implement the model_step node
- [x] Create async function `model_step(state, session, tools)`
- [x] Call `call_model(state["conversation"], tools)` and await the result
- [x] Append the result's `content` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Create an ai_step and append it to `state["steps"]`
- [x] Add the result's tokens to the running totals
- [x] Store the reply text in `state["reply"]`
- [x] Store `result["tool_calls"]` in `state["tool_calls"]` for routing
- [x] Return the updated state

## Step 5: Implement the tool_step node
- [x] Create async function `tool_step(state, session, asker_id)`
- [x] Get the tool_calls from state
- [x] For each tool call, call `call_tool(session, call.name, call.args, asker_id)`
- [x] Collect pairs of (tool_call, result_or_exception) for tool_reply
- [x] For each tool call, create a tool_step and append to steps
- [x] For successful tool calls, append `{"name": name, "data": result}` to tool_results
- [x] Create tool reply message and append to conversation
- [x] Clear `state["tool_calls"]` (no longer needed)
- [x] Return the updated state

## Step 6: Implement the routing edge
- [x] Create function `should_continue(state)`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: return "end"
- [x] Check if `state["tool_calls"]` has items: return "tools"
- [x] Otherwise return "end"

## Step 7: Build and invoke the graph
- [x] In `answer()`, get the tools list once: `await list_tools(session)`
- [x] Create initial state with the user's message in conversation, all counters at 0
- [x] Create StateGraph with the state schema
- [x] Add model_step node (binding session and tools with lambda/partial)
- [x] Add tool_step node (binding session and asker_id)
- [x] Add conditional edge from model_step using should_continue
- [x] Add edge from tool_step back to model_step
- [x] Set entry point to START -> model_step
- [x] Compile the graph
- [x] Invoke the graph with initial state
- [x] Extract and return the final state as a plain dict with required fields

## Step 8: Test the implementation
- [x] Run `uv run pytest tests/test_module3b.py` - all tests pass
- [x] Run the four ask.py commands from success criteria
- [x] Run `uv run check.py` - all lines pass
