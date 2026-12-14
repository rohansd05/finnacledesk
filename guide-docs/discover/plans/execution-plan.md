# Execution Plan: Module 5

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions with their implementations:
- `sign()`: compute HMAC-SHA256 signature
- `make_token()`: build the token string from parts
- `check_token()`: parse and validate a token
- `record_decision()`: execute the guarded UPDATE statement

**Order of implementation:**
1. `sign()` — foundation for the other functions
2. `make_token()` — uses sign() to build tokens
3. `check_token()` — the most complex function, validates everything
4. `record_decision()` — database operation, independent of the token functions

No other files will be modified. The given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`) remain unchanged.

## Tests to Write

No new test files. The locked test file `tests/test_module5.py` has 11 tests that fully cover the requirements:
- 3 tests for `sign()` and `make_token()`
- 5 tests for `check_token()` covering valid tokens, tampered tokens, wrong keys, malformed tokens, and expired tokens
- 3 tests for `record_decision()` covering first click, second click, and non-waiting claims

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module5.py` — verify all 11 Module 5 tests pass
2. `uv run pytest` — ensure earlier module tests still pass
3. `uv run approvals.py list` — verify the desk can show waiting claims with links
4. `uv run approvals.py decide "<link>"` — verify decision recording works
5. `uv run check.py` — verify code style and quality checks pass

## What We Will Not Do

- **Not changing the given files:** `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` are locked and work as-is.
- **Not adding new validation to approvals.py:** Token creation in `approvals.py` already uses correct values; our validation in `check_token()` protects against tampering, not bugs in token creation.
- **Not adding logging:** The functions are low-level utilities; `approvals.py` handles logging.
- **Not creating approval.key manually:** `approvals.py` creates it automatically on first use.
- **Not testing through the web UI:** The terminal commands and pytest are sufficient; the web pages in `approval_pages.py` are already built and tested.

## Scope

This is one deliverable: four functions in `links.py`. The implementation is straightforward Python using `hmac`, `hashlib`, and `sqlite3` modules from the standard library. No external dependencies are needed.
