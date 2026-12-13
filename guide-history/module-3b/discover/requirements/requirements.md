# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent that decides which tools to call, and a guard that refuses questions about other employees' data before any AI call happens.

## Functional Requirements

### FR1: Guard detects other employees' staff IDs
The guard examines the message text for staff IDs. A staff ID is the letter E (uppercase or lowercase) followed by 3 or 4 digits, as a whole word (for example E012, e012, E033, e1234). If the message contains any staff ID that differs from the asker's own ID, the guard returns a refusal with a polite title and reason. If the message contains no staff ID, or only the asker's own ID, the guard returns None and the message continues to the agent.

**How tested:** `test_the_guard_refuses_another_employees_id` checks "E012", "e012" and "E013" when the asker is E017. `test_the_guard_lets_through_no_id_or_the_askers_own` checks messages with no ID or only E017's own ID. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the guard runs before the agent and prevents any AI or tool call.

### FR2: Agent loops between model and tools
The agent runs a LangGraph StateGraph with two nodes: a model step that calls Gemini, and a tool step that runs the tools Gemini requested. After the model step, if Gemini asked for tools and fewer than 4 AI calls have been made, the graph goes to the tool step; otherwise it ends. After the tool step, the graph always returns to the model step. The conversation grows with each model reply and each tool reply.

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks that the agent makes 2 AI calls (one to request tools, one to answer after the tool runs) and that the tool runs. `test_the_steps_are_in_the_order_they_happened` checks the steps list is ["ai", "tool", "ai"].

### FR3: Agent stops after 4 AI calls
The agent counts AI calls. When it reaches MAX_AI_CALLS (4), it stops even if Gemini is still requesting tools. The reply field is empty ("") when the loop stops without a final text answer; handler.py's fallback message will be shown instead.

**How tested:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools, and checks that at most 4 AI calls are made.

### FR4: Agent returns structured results
The agent returns a dict with: `reply` (the model's final text, or "" if stopped early), `steps` (the "What I did" lines in order), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens` (summed over all AI calls), and `tool_results` (a list of `{"name": tool_name, "data": result}` for each tool that ran).

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks that reply, ai_calls and tool_results are present and correct. `test_the_tokens_are_added_up` checks the token counts are summed. `test_two_messages_in_a_row_through_the_chat_page` checks the agent works through the actual chat route.

### FR5: Tool errors are passed to the model
If a tool call fails, the agent passes the error back to Gemini in the next message (using tool_reply), so the model can try a different approach or explain the problem to the user. The agent does not stop on a tool error.

**How tested:** Implicit in the given tool_reply() and tool_step() functions, which already format errors. No specific test in test_module3b.py covers this, but the structure supports it.

## Guardrails (enforced in code)

### G1: Refused messages never reach the AI model
The guard runs before the agent. If the guard returns a refusal, handler.py stops and returns the refusal immediately, without calling the agent or making any AI call. This guarantees that a question about another employee's claims never reaches Gemini.

**How enforced:** handler.py checks `guard.refusal_for(text, asker_id)` and returns early if it's not None, before calling `agent.answer()`. The guard's regex check runs entirely in Python code, with no AI involvement.

**How tested:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` patches the model and confirms `model.calls == 0` when a message is refused.

### G2: The agent stops after 4 AI calls
The agent tracks ai_calls in state and increments it after every call_model(). The routing edge from the model step checks whether ai_calls >= MAX_AI_CALLS, and if so, routes to END instead of the tool step, even if Gemini requested tools. This prevents a confused or looping model from spending money.

**How enforced:** The conditional edge reads state["ai_calls"] and state["tool_calls"], and routes to END if ai_calls >= MAX_AI_CALLS. The counter is updated in the model step node, which runs before the edge decides.

**How tested:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times, and checks that `model.calls <= 4` and `result["ai_calls"] <= 4`.

## Success Criteria (from the module prompt)

The module is done when:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.
4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.
5. `uv run check.py` passes every line.
