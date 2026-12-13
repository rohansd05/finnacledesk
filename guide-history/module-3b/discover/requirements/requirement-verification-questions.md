# Requirements Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When checking for staff IDs in the guard, should it detect variations like:
- A) Only the exact pattern E\d{3} (uppercase E followed by exactly 3 digits)
- B) Case-insensitive E\d{3} (e012, E012, etc.)
- C) With or without spaces (E 012, E012)
- D) Other (please describe)

**Recommended:** B - Case-insensitive E\d{3}, matching the test cases which include "e012" in lowercase.

**Why:** The tests explicitly check both "E012" and "e012", so case-insensitive matching is required.

[Answer]: D "The letter E, in capitals or not, followed by three or four digits, as a whole word." Why: Kiro has recommended "E and 1 or more digits", which is looser than our staff IDs need and could refuse a harmless message.

---

## Question 2: Multiple staff IDs in one message
If a message contains multiple staff IDs (for example "Compare E012's claims with E015's claims"), should the guard:
- A) Refuse if ANY of them differs from the asker's ID
- B) Refuse only if ALL of them differ from the asker's ID
- C) Allow if at least one matches the asker's ID
- D) Other (please describe)

**Recommended:** A - Refuse if any staff ID differs from the asker's ID.

**Why:** The guardrail is about privacy: we must not let an employee see another employee's data, so if the message mentions any other ID, refuse before the AI sees it.

[Answer]: A

---

## Question 3: Refusal message tone
The refusal's title and reason should be:
- A) Technical and brief ("Access denied", "Unauthorized staff ID")
- B) Polite and explanatory ("You can only view your own claims", with reason explaining privacy)
- C) Formal ("Policy violation: cross-employee data access")
- D) Other (please describe)

**Recommended:** B - Polite and explanatory.

**Why:** The user is an employee asking for help, not an attacker. A clear, polite message helps them understand what went wrong and what they can ask instead.

[Answer]: B

---

## Question 4: Agent loop termination
When the agent reaches MAX_AI_CALLS (4 calls) without a final answer, should it:
- A) Return an empty reply ("") and stop
- B) Return a helpful message like "I couldn't complete this request" and stop
- C) Let handler.py's fallback handle it (FINANCE_TEAM_REPLY)
- D) Other (please describe)

**Recommended:** A - Return an empty reply ("").

**Why:** The test `test_the_agent_stops_after_four_ai_calls` expects `result["reply"]` to exist but doesn't check its value when the loop stops early. handler.py already has fallback logic: if `result.get("reply")` is empty, it shows FINANCE_TEAM_REPLY.

[Answer]:A

---

## Question 5: LangGraph state structure
The state should track:
- A) Only conversation (list of Content objects) and let the graph compute everything else
- B) Conversation, ai_calls counter, steps list, reply text, tokens, and tool_results
- C) Everything in option B, plus a "should_continue" flag
- D) Other (please describe)

**Recommended:** B - Conversation, ai_calls counter, steps list, reply text, tokens, and tool_results.

**Why:** The return value needs these fields, and the routing edge must check ai_calls and whether tool_calls exist. Computing them inside nodes and storing them in state keeps the logic clear: nodes update state, edges read it and decide where to go.

[Answer]: D "The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order."

---

## Question 6: Tool call error handling
If a tool call fails (returns an Exception from call_tool), should the agent:
- A) Stop immediately and return the error
- B) Pass the error back to the model in tool_reply() and let it decide what to do
- C) Retry the tool call once
- D) Other (please describe)

**Recommended:** B - Pass the error back to the model in tool_reply().

**Why:** The model_tools.tool_reply() function already accepts (tool_call, result_or_error) tuples and formats errors for Gemini. Letting the model see the error means it can try a different tool or explain the problem to the user, which is more robust than stopping.

[Answer]: D "Tell the model. The given tool_reply() and tool_step() already handle a failed tool."

---

## Assumptions

1. **LangGraph setup:** I'll use `StateGraph` with `TypedDict` for the state schema, defining nodes for the model step and tool step, and a conditional edge from the model step that routes to either the tool step (if tools were requested and we're under the limit) or END (if the model gave a text answer or we hit the limit).

2. **Staff ID detection:** The regex will be case-insensitive `\b[Ee]\d{3}\b` with word boundaries to avoid matching inside larger strings like "E0123" or "SE012".

3. **Conversation initialization:** The conversation starts with `[types.Content(role="user", parts=[types.Part(text=text)])]` as the stub shows, and grows with each model reply and tool reply.

4. **Tool results format:** Each tool result will be `{"name": tool_name, "data": result}` where `result` is the JSON data the tool returned (a list, dict, or None), not the error message if it failed. Errors go in steps for visibility but not in tool_results, to match how handler.py's _add_citations() uses tool_results.

5. **Steps order:** Steps are appended in the order things happen: ai_step after each call_model, tool_step after each call_tool. The list is built incrementally in state, not reconstructed at the end.

6. **Token accumulation:** input_tokens, output_tokens, and total_tokens are summed across all AI calls by adding each result's usage_metadata to running totals in state.
