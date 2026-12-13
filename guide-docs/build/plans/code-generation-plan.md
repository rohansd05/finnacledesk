# Code Generation Plan - Module 3a

## File: finnacle_mcp_server/server.py

### Step 1: Import csv module
- [x] Add `import csv` at the top with the other imports
- [x] Add `from pathlib import Path` for file path handling

### Step 2: Create the empty input model
- [x] Define `class GetMyExpenseClaimsInput(BaseModel)` with no fields
- [x] Add a docstring: "Empty input model: get_my_expense_claims takes no parameters."
- [x] Place this after the `SearchHandbookInput` class

### Step 3: Write the CSV reading helper function
- [x] Define `def _read_expense_claims(asker_id: str) -> list[dict]:`
- [x] Build path: `Path("data/expense_claims.csv")`
- [x] Open the CSV with `csv.DictReader`
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Convert `row["amount"]` from string to integer
- [x] Keep all other fields as strings (they're already in correct format)
- [x] Collect filtered rows into a list
- [x] Sort the list by `expense_date` in descending order using `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`
- [x] Return the sorted list

### Step 4: Write the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write docstring with:
  - What it returns: "Get the expense claims of the employee who is asking"
  - Field list: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees, integer), status, decided_by, submitted_on (YYYY-MM-DD)
  - State it takes no input
  - Return format: JSON array
- [x] Read asker: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check asker exists: `if not asker_id: raise ValueError("Missing asker_id in request metadata")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Call helper: `claims = _read_expense_claims(asker_id)`
- [x] Return JSON: `return json.dumps(claims, ensure_ascii=False)`

### Step 5: Verify placement
- [x] Confirm the tool is added after the existing `search_handbook` tool
- [x] Confirm the comment "Module 3a: add the get_my_expense_claims tool below this line." is replaced
