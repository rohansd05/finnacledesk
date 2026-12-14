# Code Generation Plan: Module 5

## File: links.py

### Step 1: Import required modules
- [x] Add `import hmac` at the top of the file
- [x] Add `import hashlib` at the top of the file
- [x] Add `import re` at the top of the file for pattern matching claim IDs

### Step 2: Implement sign() function
- [x] Encode the payload string as UTF-8 bytes
- [x] Create HMAC-SHA256 hash using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the digest in hexadecimal format using `.hexdigest()`
- [x] Return the hex string (automatically lowercase from hexdigest())

### Step 3: Implement make_token() function
- [x] Build the payload: join claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Append the signature to the payload with a dot: `f"{payload}.{signature}"`
- [x] Return the complete token string

### Step 4: Implement check_token() function (validation and parsing)
- [x] Check if token is None or empty/whitespace after strip, return `("invalid", "", "")`
- [x] Split token on dots, check for exactly 4 parts, otherwise return `("invalid", "", "")`
- [x] Extract the four parts: claim_id, decision, expiry_str, signature
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex, otherwise return `("invalid", "", "")`
- [x] Validate decision is either "approve" or "reject", otherwise return `("invalid", "", "")`
- [x] Validate expiry_str is all digits using `.isdigit()`, otherwise return `("invalid", "", "")`
- [x] Validate signature is exactly 64 characters and all hex (0-9a-f), otherwise return `("invalid", "", "")`
- [x] Convert expiry_str to int
- [x] Rebuild the payload from first three parts: `f"{claim_id}.{decision}.{expiry}"`
- [x] Compute expected signature using `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_signature, signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if now >= expiry (at or after means expired)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 5: Implement record_decision() function (database operation)
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: `(new_status, "manager", claim_id, "manager_review")`
- [x] Get the row count from the cursor: `cursor.rowcount`
- [x] Return `True` if rowcount is 1 (this click was first), `False` if rowcount is 0 (already decided)

### Step 6: Remove NotImplementedError placeholders
- [x] Delete all four `raise NotImplementedError(...)` lines from the original functions
