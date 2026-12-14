# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py` — Fill in `decide_claim()`
Replace the `raise NotImplementedError` with the implementation of the three rules. This is the only application file that changes.

**What it will do:**
- Parse the expense_date string to a `datetime.date` object
- Build a set of (normalized_vendor, date) pairs from `earlier_claims` for fast duplicate lookup
- Check FIN-001 (meal limit): look up the grade in `rules["meal_limit"]`, compare amount to limit
- Check FIN-003 (deadline): calculate `(today - expense_date).days`, refuse if > 30
- Check FIN-008 (duplicate): check if (normalized_vendor, expense_date) is in the earlier claims set
- Return all three check results with rule_id, name, what was compared, and pass/fail
- Determine final decision: refused (FIN-008 or FIN-003), approved (all pass), or manager_review (anything else)

## Tests to Write

No new tests. The locked test file `tests/test_module4.py` has 11 tests that cover all three rules, edge cases (at limit, one over limit, 30 vs 31 days, different grades), and the decision logic (duplicate wins over deadline).

## Tests to Run

1. `uv run pytest tests/test_module4.py` — the 11 locked tests for `decide_claim()`
2. `uv run pytest` — all tests including earlier modules (regression check)
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — integration test that the full flow approves a valid claim
4. `uv run check.py` — linting and code quality checks

## What We Will Not Do

- Change any other files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py`)
- Add validation for missing fields or wrong types in the input dicts — the caller ensures inputs are correct
- Add logging or print statements — this is a pure function
- Add configuration or feature flags — the rules are passed as arguments
- Add extra tests (unless one is needed during development, in a new file)
- Optimize beyond the required set-based duplicate detection — the requirements already specify the approach

## Order of Work

1. Write a helper function to normalize vendor names (uppercase, strip and collapse spaces)
2. Fill in `decide_claim()`:
   - Parse dates
   - Build the duplicate set from `earlier_claims`
   - Run the three checks in order
   - Determine the final decision based on which checks failed
   - Return the result dict
3. Run the tests and fix any failures
4. Run the integration test with RC-14
5. Run `check.py` and fix any linting issues
