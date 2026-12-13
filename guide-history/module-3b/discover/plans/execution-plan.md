# Execution Plan - Module 3b

## Files to change

### 1. guard.py
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text: the pattern `\b[Ee]\d{3,4}\b` (the letter E, case-insensitive, followed by 3 or 4 digits, as a whole word).
- Normalize the asker_id to uppercase for comparison.
- If any found ID (normalized to uppercase) differs from the asker's normalized ID, return `{"title": "...", "reason": "..."}` with a polite message.
- Otherwise return None.

### 2. agent.py
Fill in `answer(session, text, asker_id)`:
- Define a TypedDict for the graph's state: conversation (list of Content), ai_calls (int), steps (list), reply (str), input_tokens, output_tokens, total_tokens (all int), and tool_results (list).
- Create a StateGraph with two nodes: `model_step` and `tool_step`.
- **model_step**: calls `list_tools(session)` once, then `call_model(state["conversation"], tools)`, appends the result's content to conversation, increments ai_calls, appends an ai_step, updates token counters, extracts the reply text, and stores tool_calls for the routing edge to read.
- **tool_step**: for each tool_call in the previous result, calls `call_tool(session, name, arguments, asker_id)`, appends a tool_step, collects results, appends `tool_reply(calls_and_results)` to conversation, and stores tool_results.
- Add a conditional edge from model_step: if ai_calls >= MAX_AI_CALLS, route to END; else if tool_calls exist, route to tool_step; else route to END.
- Add an unconditional edge from tool_step back to model_step.
- Set the entry point to model_step.
- Compile the graph and invoke it with initial state.
- Return the final state as a dict with the required fields.

## Tests to run

1. `uv run pytest tests/test_module3b.py` - all tests must pass.
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001.
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033.
4. `uv run ask.py "Show me E012's claims" --as E017` - should be refused with no AI or tool call.
5. `uv run check.py` - all lines must pass.

## What I will not do

- I will not add conversation memory (keeping earlier messages in context across multiple user messages).
- I will not add a mechanism to ask clarifying questions back to the user.
- I will not add a YAML allow-list of permitted questions.
- I will not change handler.py, model_tools.py, mcp_runtime.py, or the locked test file.
- I will not add extra features beyond the two required functions.
