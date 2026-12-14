# Code Generation Plan: Module 4

## Steps

### Step 1: Write vendor normalization helper
- [x] Add a helper function `_normalize_vendor(vendor: str) -> str` above `decide_claim()`
- [x] It converts to uppercase, strips leading/trailing spaces, and collapses multiple spaces to one using `" ".join(vendor.split())`
- [x] This handles "Cafe  Aroma ", "CAFE AROMA", "cafe aroma" all becoming "CAFE AROMA"

### Step 2: Parse the expense date
- [x] Inside `decide_claim()`, parse `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`
- [x] This works for "YYYY-MM-DD" format and is simpler than `strptime()`

### Step 3: Build the duplicate detection set
- [x] Create a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`
- [x] Use a set comprehension: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`
- [x] This is built once at the start, so each duplicate check is a fast O(1) lookup

### Step 4: Check FIN-001 (meal limit)
- [x] Get the meal limit for the claim's grade from `rules["meal_limit"].get(claim["grade"])`
- [x] If the grade is not in the dict (returns `None`), the check fails (manager review)
- [x] If the amount is over the limit, the check fails
- [x] If at or under the limit, the check passes
- [x] Record the check with `rule_id` "FIN-001", `name` "Meal limit for grade", `checked` describing what was compared (amount vs limit for grade), and `passed` boolean

### Step 5: Check FIN-003 (deadline)
- [x] Calculate the age in days: `age_days = (today - expense_date).days`
- [x] The check passes if `age_days <= rules["max_age_days"]` (30)
- [x] Record the check with `rule_id` "FIN-003", `name` "Expense within deadline", `checked` describing the age and limit, and `passed` boolean

### Step 6: Check FIN-008 (duplicate)
- [x] Normalize the claim's vendor with `_normalize_vendor(claim["vendor"])`
- [x] Check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set
- [x] The check fails if it's a duplicate (in the set), passes otherwise
- [x] Record the check with `rule_id` "FIN-008", `name` "No duplicate claim", `checked` describing the vendor and date, and `passed` boolean

### Step 7: Determine the final decision
- [x] Collect all three checks in a list
- [x] If FIN-008 failed (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- [x] Else if FIN-003 failed (deadline), return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- [x] Else if FIN-001 failed (meal limit or no known grade), return `{"decision": "manager_review", "decided_by": "", "checks": checks}`
- [x] Else all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`

### Step 8: Run the locked tests
- [x] Run `uv run pytest tests/test_module4.py -v`
- [x] All 11 tests must pass
- [x] If any fail, read the failure message and fix the logic

### Step 9: Run the full test suite (regression)
- [x] Run `uv run pytest -v`
- [x] All tests from earlier modules must still pass
- [x] If any fail, check if the change to `claim_rules.py` affected them (it shouldn't, since it was empty)

### Step 10: Run the integration test
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012`
- [x] Then run `uv run ask.py "Yes, file it" --as E012`
- [x] The output must show "Approved automatically (AUTO-001)"
- [x] If not, check the claim details and the decision logic

### Step 11: Run code quality checks
- [x] Run `uv run check.py`
- [x] All checks must pass
- [x] If any fail (formatting, linting), fix them

### Step 12: Write test report
- [x] Quote the real output from each test run (pytest module 4, pytest all, integration test, check.py)
- [x] The test report goes in the stop message, not in a file
