# Code Generation Plan: Module 5

## Implementation steps

### Step 1: Import required modules
- [x] Add `import hmac` and `import hashlib` at the top of `links.py`

### Step 2: Implement `sign()`
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hex digest as a lowercase string using `.hexdigest()`

### Step 3: Implement `make_token()`
- [x] Build the payload by joining `claim_id`, `decision`, and `str(expires_at)` with dots
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the payload with the signature appended: `payload + "." + signature`

### Step 4: Implement `check_token()` — form validation
- [x] Split the token on dots; if not exactly 4 parts, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id`, `decision`, `expiry_str`, `signature`
- [x] Validate claim ID matches pattern `EXP-` followed by digits using regex or manual check
- [x] Validate decision is exactly `"approve"` or `"reject"`
- [x] Validate expiry_str contains only digits
- [x] Validate signature is exactly 64 hexadecimal characters (lowercase or uppercase)
- [x] If any validation fails, return `("invalid", "", "")`

### Step 5: Implement `check_token()` — signature validation
- [x] Rebuild the payload from the first three parts: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Call `sign(payload, key)` to get the expected signature
- [x] Compare with `hmac.compare_digest(expected_signature, signature)`
- [x] If they don't match, return `("invalid", "", "")`

### Step 6: Implement `check_token()` — expiry validation
- [x] Convert `expiry_str` to an integer `expires_at`
- [x] If `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

### Step 7: Implement `record_decision()`
- [x] Get a cursor from the connection
- [x] Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Check `cursor.rowcount`: return `True` if it's 1, `False` otherwise

### Step 8: Verify implementation
- [x] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [x] Run `uv run pytest` and confirm all earlier tests still pass
- [x] Run `uv run check.py` and confirm every line passes
