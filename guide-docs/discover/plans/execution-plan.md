# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only file that changes in this module.

**What will be added:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- The `@mcp.tool()` decorated function `get_my_expense_claims` 
- A helper function to read and filter the CSV data
- Logging that matches the existing `search_handbook` pattern

## Work Units

### Unit 1: Add the claims tool to the MCP server

**Files:**
- `finnacle_mcp_server/server.py` - add tool, input model, and CSV reading logic

**Steps:**
1. Create `GetMyExpenseClaimsInput(BaseModel)` with no fields to enforce zero inputs
2. Write a helper function `_read_expense_claims(asker_id: str) -> list[dict]` that:
   - Reads `data/expense_claims.csv` using Python's csv module
   - Filters rows where `employee_id` matches the asker
   - Converts `amount` to integer
   - Sorts by `expense_date` descending (newest first)
   - Returns a list of dictionaries with all CSV fields
3. Add the `@mcp.tool()` decorated function with:
   - No parameters except `ctx: Context`
   - Docstring describing what it returns and field formats
   - Read asker with `getattr(ctx.request_context.meta, "asker_id", None)`
   - Raise `ValueError("Missing asker_id in request metadata")` if no asker
   - Log with `logger.info("get_my_expense_claims called by %s", asker_id)`
   - Call the helper function and return JSON with `json.dumps()`

**Tests after this unit:**
- `uv run pytest tests/test_module3a.py` - all 7 tests should pass
- `uv run tools_check.py --as E017` - should show EXP-0033 only
- `uv run tools_check.py --as E012` - should show EXP-0031 and EXP-0027

## Tests to Write

No new tests are needed. The locked test file `tests/test_module3a.py` contains 7 tests that fully specify the tool's behavior.

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - run all module 3a tests
2. `uv run tools_check.py --as E017` - verify E017 sees only their claim
3. `uv run tools_check.py --as E012` - verify E012 sees only their claims  
4. `uv run check.py` - verify all system checks still pass

## What We Will NOT Do

- Change any given files: `mcp_runtime.py`, `tests/test_module3a.py`, data CSV files
- Add agent logic to decide when to call this tool (Module 3b)
- Integrate the tool into the chat page handler (Module 3b)
- Add extra tests (the locked tests are sufficient)
- Modify the MCP library version (stays at 1.30.0)
- Add filtering, search, or pagination features
- Validate asker exists in employees.csv
