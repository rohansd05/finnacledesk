# Audit Trail - Module 3a

## Start, 2026-12-13T10:38:41Z
**Student said:** 
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read existing code: `server.py`, tests, data files, `mcp_runtime.py`, `pyproject.toml`, and `check.py`.

**Decision:** Starting Module 3a. Created folder structure and state file. Moving to Requirements stage.

## Requirements, 2026-12-13T10:56:25Z
**Student said:** "i have answered , now proceed"

**Done:** Wrote questions file, received answers (sort by expense_date, error message A, logging A, empty list A, amount integer A, no validation A). Wrote requirements.md with 8 functional requirements and 3 guardrails.

**Decision:** Requirements approved. Moving to Execution plan stage.

## Execution Plan, 2026-12-13T10:57:50Z
**Student said:** "proceed"

**Done:** Writing execution plan.

**Decision:** Execution plan written. Checking against checklist.

## Code Generation Plan, 2026-12-13T11:03:48Z
**Student said:** "proceed"

**Done:** Writing code generation plan with checkboxes.

**Decision:** Code generation plan in progress.

## Code and Test Run, 2026-12-13T11:07:16Z
**Student said:** "proceed"

**Done:** Writing the code according to the plan.

**Decision:** Implementing the tool in finnacle_mcp_server/server.py.

## Finish, 2026-12-13T11:18:52Z
**Student said:** "proceed"

**Done:** Code complete and all tests pass. Writing Finish entry in audit.md and updating guide-state.md before commit.

**Decision:** Preparing for commit.

---

## Module 3a - Finish Summary

### What Was Built

Added the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`. This tool allows employees to retrieve their own expense claims while enforcing the critical security rule: an employee can never see another employee's claims.

### Key Design Decisions

1. **Zero inputs:** The tool has no parameters. An empty Pydantic model (`GetMyExpenseClaimsInput`) enforces this, making it impossible for the AI model to specify which employee's claims to retrieve.

2. **Asker from system metadata:** The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id` using `getattr()`. This comes from the desk's infrastructure (`mcp_runtime.py`), never from the AI model.

3. **Sort by expense_date:** Claims are sorted by the `expense_date` field (when the expense occurred) in descending order, showing the most recent expenses first.

4. **All CSV fields included:** Each claim JSON object contains all 9 fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount (as integer), status, decided_by, submitted_on.

5. **Fail secure:** If `asker_id` is missing from the request metadata, the tool raises `ValueError("Missing asker_id in request metadata")` immediately rather than returning any data.

### Files Changed

- `finnacle_mcp_server/server.py`: Added imports (csv, Path), empty input model, helper function `_read_expense_claims()`, and the `@mcp.tool()` decorated `get_my_expense_claims()` function.

### Test Results

All success criteria met:

1. **pytest tests/test_module3a.py**: 7 passed in 10.53s
2. **tools_check.py --as E017**: Returns 1 claim (EXP-0033 only)
3. **tools_check.py --as E012**: Returns 2 claims (EXP-0031, EXP-0027) in correct order
4. **check.py**: 8/8 checks passed

### What Was NOT Built (Out of Scope)

- Agent logic to decide when to call this tool (Module 3b)
- Integration into the chat page (Module 3b)
- Additional filtering, search, or pagination features
- Validation that asker exists in employees.csv

### Suggestion for Future Enhancement

Consider adding a tool parameter for filtering by status (e.g., only "pending" claims) while maintaining the security guarantee that the asker_id still comes from metadata only.
