# Requirements Verification Questions: Module 5

## Question 1: Token structure validation

When a token arrives with an unexpected form (like missing parts, wrong number of dots, or non-hex signature), should `check_token()` return `("invalid", "", "")` immediately, or should it first try to verify the signature part that exists?

**Options:**
A. Return `("invalid", "", "")` immediately when the form is wrong, before any signature check (Recommended)
B. Try to verify whatever signature exists, then return invalid if form is wrong
C. Parse what you can and return partial claim_id/decision even when invalid
D. Other (please describe)

**Recommendation:** A — The docstring says to return empty strings for claim_id and decision when invalid, and checking a malformed token's signature wastes time. Fail fast on bad form.

**Why:** A malformed token cannot be valid, so checking its signature provides no security value and only uses computation.

[Answer]: A

---

## Question 2: Expiry boundary condition

The docstring says "now is at or after the expiry" means expired. Should a token with `expires_at = 1800000000` be treated as expired when `now = 1800000000` (exact match)?

**Options:**
A. Yes, treat exact match as expired (Recommended)
B. No, only after (greater than) is expired
C. Add a grace period (e.g., 1 second)
D. Other (please describe)

**Recommendation:** A — The docstring says "at or after", which includes equality. The test file confirms this: `test_an_expired_link_is_refused` checks both `NOW - 1` and `NOW` (exact match).

**Why:** The language "at or after" is explicit, and the test verifies this behavior.

[Answer]: A

---

## Question 3: Claim ID format validation

The docstring mentions claim IDs "look like EXP-0035". Should `check_token()` enforce this pattern strictly (must start with letters, have a hyphen, then digits), or accept any non-empty claim_id part?

**Options:**
A. Accept any non-empty claim_id string in the token (Recommended)
B. Enforce the EXP-NNNN pattern strictly
C. Check only that it's not empty and has reasonable length
D. Other (please describe)

**Recommendation:** A — The docstring says claim IDs "look like" that pattern (descriptive, not prescriptive). The test file uses "EXP-0035" and "EXP-0036" but doesn't test pattern rejection. Since `approvals.py` controls what goes into tokens, we can trust the format there and avoid duplicate validation.

**Why:** The docstring describes the form but doesn't require validation, and the given code already controls token creation.

[Answer]: B

---

## Question 4: Race condition in record_decision

If two clicks arrive at exactly the same moment, both could try to UPDATE the same claim. The guarded UPDATE with `WHERE status = 'manager_review'` ensures only one succeeds, but should we handle any database locking errors explicitly?

**Options:**
A. Let any database locking errors propagate naturally; the caller owns retry logic (Recommended)
B. Catch locking errors and return False
C. Add a RETRY loop inside record_decision
D. Other (please describe)

**Recommendation:** A — The function's contract is simple: return True if this click was first, False otherwise. The docstring says `approvals.py` runs it inside a transaction with `BEGIN IMMEDIATE`, which handles locking. Any unexpected error should propagate so the caller can decide.

**Why:** The function doesn't commit, so it can't handle transaction retry itself. The caller owns the transaction and should handle retries.

[Answer]: A

---

## Question 5: Empty or whitespace-only tokens

Should `check_token()` treat an empty string or whitespace-only string as invalid?

**Options:**
A. Yes, treat empty/whitespace as invalid (Recommended)
B. No, let the parsing fail naturally and catch the exception
C. Only check for empty, allow whitespace to be parsed
D. Other (please describe)

**Recommendation:** A — The test file has `test_a_badly_formed_token_is_refused` which includes `""` as a test case expecting `("invalid", "", "")`. Explicit handling is clearer than relying on exception catching.

**Why:** The test explicitly checks empty string, and it's cleaner to validate early.

[Answer]: A

---

## Assumptions

1. **The secret key is always 32 bytes:** `approvals.py` creates it with `secrets.token_bytes(32)`, and the test file uses `KEY = b"k" * 32`. All calls will use 32-byte keys.

2. **Token parts are always joined with dots:** The docstring specifies the format exactly: `claim_id.decision.expires_at.signature`. We'll split on dots and expect exactly 4 parts.

3. **The signature is always lowercase hex:** The docstring says "64 lower-case hexadecimal characters", and the test checks this with the character set check.

4. **Decision values are only "approve" or "reject":** The docstring specifies these two values, and `approvals.py` uses `DECISIONS = {"approve": "approved", "reject": "rejected"}`.

5. **Expiry times fit in a Python int:** The test uses `NOW = 1_800_000_000`, which is well within Python's int range. We won't check for overflow.

6. **The database schema matches the test:** The test creates a table with `(claim_id TEXT PRIMARY KEY, status TEXT, decided_by TEXT)`, and `record_decision()` will update `status` and `decided_by`.
