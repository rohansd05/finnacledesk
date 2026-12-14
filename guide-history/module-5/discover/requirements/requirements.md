# Requirements: Module 5 — Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` that create and verify signed approval links, and record the manager's decision exactly once. These functions prevent link forgery and ensure that only the first click on Approve or Reject is recorded, even if multiple clicks arrive simultaneously.

## Functional Requirements

### FR1: Create a cryptographic signature for a token payload
**Function:** `sign(payload: str, key: bytes) -> str`

The signature is an HMAC-SHA256 hash of the payload (encoded as UTF-8) using the secret key. The output is 64 lowercase hexadecimal characters.

**How tested:** Unit test `test_the_signature_is_hmac_sha256_in_hex` verifies that the signature for a known payload and key matches the expected hex string, that different payloads and keys produce different signatures, and that all characters are valid hex.

### FR2: Create a signed token from its parts
**Function:** `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`

Combine the claim_id, decision (approve or reject), and expiry time (seconds since 1970 UTC) with a dot separator, then append the signature of those three parts. The result is `claim_id.decision.expires_at.signature`.

**How tested:** Unit test `test_a_good_link_works` creates a token and verifies it has the correct structure (starts with the claim_id, has 3 dots, correct number of parts).

### FR3: Validate and parse a signed token
**Function:** `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`

Parse the token into four parts. Check that:
- The token has exactly 4 parts separated by dots
- The claim_id matches the pattern `EXP-` followed by digits (e.g., `EXP-0035`)
- The decision is either `approve` or `reject`
- The expiry is all digits
- The signature is exactly 64 hexadecimal characters
- The signature matches the HMAC-SHA256 of the first three parts (compared using `hmac.compare_digest` to prevent timing attacks)
- The current time (`now`) is before the expiry time

Return `("invalid", "", "")` if the form is wrong or the signature doesn't match. Return `("expired", claim_id, decision)` if the signature is valid but the current time is at or after the expiry. Return `("ok", claim_id, decision)` if all checks pass.

**How tested:** 
- `test_a_good_link_works`: valid token returns `("ok", claim_id, decision)`
- `test_a_changed_letter_is_refused`: altering any part of the token returns `("invalid", "", "")`
- `test_a_link_signed_with_another_key_is_refused`: wrong key returns invalid
- `test_a_badly_formed_token_is_refused`: malformed tokens (empty string, wrong number of parts, wrong decision value) return invalid
- `test_an_expired_link_is_refused`: expired token returns `("expired", claim_id, decision)`

### FR4: Record the manager's decision exactly once
**Function:** `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`

Execute one UPDATE statement that changes the claim's status to `new_status` and sets `decided_by` to `'manager'`, but only if the claim's current status is `'manager_review'`. Use a WHERE clause with both conditions: `WHERE claim_id = ? AND status = 'manager_review'`. The row count from the UPDATE tells whether this click was first (1 row changed) or whether someone already decided (0 rows changed). Return True if this click was first, False otherwise. Do not commit; the caller manages the transaction.

**How tested:**
- `test_the_first_click_records_the_decision`: first call returns True and updates the database
- `test_a_second_click_changes_nothing`: second call returns False and leaves the database unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed`: a claim with a different status is never updated

## Guardrails

### GR1: Signatures must be compared with timing-safe comparison
**What must never happen:** Comparing signatures with `==`, which could reveal information about how much of a forged signature was correct based on how long the comparison takes.

**How enforced:** The `check_token()` function uses `hmac.compare_digest()` to compare the expected signature with the token's signature. This function takes constant time regardless of where the mismatch occurs, preventing timing attacks.

### GR2: Race conditions must not allow multiple decisions
**What must never happen:** Two clicks arriving at the same moment must not both succeed. Only one decision can be recorded.

**How enforced:** The `record_decision()` function uses a single guarded UPDATE statement with `WHERE status = 'manager_review'`. SQLite ensures that only one transaction can change the row from `manager_review` to the new status. The second transaction will find zero rows matching the WHERE clause (because the first already changed the status) and return False. No separate read-then-write is used, which would allow both transactions to read `manager_review` before either writes.

### GR3: The secret key must never be exposed
**What must never happen:** The secret key must never be printed, logged, or committed to version control.

**How enforced:** The key lives in `data/approval.key` (already in `.gitignore`), and only `approvals.py` reads it. The functions in `links.py` receive the key as a parameter and use it only for cryptographic operations. No logging or printing of the key occurs. The finish checklist includes a grep to ensure no key is staged for commit.

### GR4: Invalid tokens must fail fast
**What must never happen:** Processing an obviously malformed token (empty string, wrong number of parts, non-hex signature) should not waste time on cryptographic operations.

**How enforced:** The `check_token()` function validates the token's structure first: check for empty input, split on dots and verify 4 parts, check the claim_id pattern, verify the decision is approve or reject, verify the expiry is digits, and verify the signature is 64 hex characters. Only after all structural checks pass does the function compute and compare the signature.

## Testing Summary

All requirements are verified by the locked test file `tests/test_module5.py` (11 tests) and the success criteria:
- Module 5 tests pass
- All earlier module tests still pass
- `uv run approvals.py list` shows waiting claims with links
- `uv run approvals.py decide <link>` records the first decision and refuses the second
- `uv run check.py` passes
