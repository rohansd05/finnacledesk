# Requirements - Module 3a: get_my_expense_claims Tool

## Goal

Add the `get_my_expense_claims` tool to the MCP server so an employee can retrieve their own expense claims. The tool enforces the critical security rule: an employee sees only their own claims, never another employee's data.

## Functional Requirements

### FR1: Tool Declaration
The tool is declared with `@mcp.tool()` in `finnacle_mcp_server/server.py` and named `get_my_expense_claims`.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_exists` passes.

### FR2: No User Inputs
The tool has zero input parameters. A Pydantic model with no fields enforces this. The AI model cannot specify which employee's claims to retrieve.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes.

### FR3: Read Asker from System Metadata
The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. If no asker is present, the tool raises a `ValueError` with the message "Missing asker_id in request metadata".

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes.

### FR4: Return Only the Asker's Claims
The tool reads `data/expense_claims.csv`, filters to rows where `employee_id` matches the asker, and returns them as a JSON array. An employee with no claims gets an empty array `[]`. An unknown employee ID also gets `[]`.

**Test:** 
- `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes (E017 sees only EXP-0033)
- `uv run tools_check.py --as E017` shows only EXP-0033
- `uv run tools_check.py --as E012` shows only EXP-0031 and EXP-0027
- `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes (E999 gets empty list)

### FR5: Sort by Expense Date, Newest First
Claims are sorted by `expense_date` in descending order (most recent expense first).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes (E012's claims appear as EXP-0031 then EXP-0027).

### FR6: Include All CSV Fields
Each claim in the JSON output contains all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates remain as YYYY-MM-DD strings. Amounts are integers (rupees). Empty `decided_by` values become empty strings.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes.

### FR7: AI-Readable Description
The tool's docstring describes what it returns, the format of each field (dates as YYYY-MM-DD, amounts in rupees as integers), and that it takes no input.

**Test:** Manual review of the docstring confirms it guides the AI model correctly.

### FR8: Logging
The tool logs to standard error (not stdout) with the pattern `logger.info("get_my_expense_claims called by %s", asker_id)`, matching the existing `search_handbook` pattern.

**Test:** Manual check of log output during test runs (logs go to stderr, not interfering with MCP protocol on stdout).

## Guardrails

### G1: No Cross-Employee Data Leakage
The tool has no input parameter for employee ID. The asker comes from system metadata only, never from the AI model. This makes it impossible for the model to request another employee's claims.

**Enforcement:** The Pydantic input model has no fields. The test `test_the_tool_takes_no_inputs` verifies the schema has no properties.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes.

### G2: MCP Protocol Integrity
All logging uses stderr. No print statements or stdout writes appear in the tool, ensuring the MCP server's JSON protocol over stdout is never corrupted.

**Enforcement:** Code review confirms `logger.info()` is used (logs to stderr by default), not `print()`.

**Test:** `uv run tools_check.py --as E012` completes successfully without protocol errors.

### G3: Fail Secure on Missing Asker
If the request metadata contains no asker_id, the tool raises an error immediately rather than returning all claims or an empty list.

**Enforcement:** The first line of the tool checks `asker_id` and raises `ValueError` if None.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes.

## Out of Scope

- Building an agent that decides when to call this tool (Module 3b)
- Integrating this tool into the chat page (Module 3b)
- Adding filtering, search, or pagination to the claims list
- Validating that the asker exists in `employees.csv`
- Writing new tests beyond the locked `test_module3a.py`

## Success Criteria

All four commands produce passing output:

1. `uv run pytest tests/test_module3a.py` - all 7 tests pass
2. `uv run tools_check.py --as E017` - shows only EXP-0033
3. `uv run tools_check.py --as E012` - shows EXP-0031 and EXP-0027
4. `uv run check.py` - all checks pass
