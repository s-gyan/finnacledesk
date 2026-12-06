# Requirements: Module 5 — Signed approval links with "first click wins"

## Goal

The manager receives Approve and Reject links for claims that failed automatic checks. Each link must be unforgeable: changing any character breaks it. And only the first decision counts: clicking Approve twice, or Approve then Reject, leaves the first decision in place even if both clicks arrive simultaneously.

## Functional requirements

### R1: Create a cryptographic signature
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string (encoded as UTF-8 bytes) using the secret key, and returns it as 64 lowercase hexadecimal characters.

**Test:** The test calls `sign("EXP-0035.approve.1800172800", KEY)` and checks that the result is exactly the expected 64-character hex string from a reference implementation.

### R2: Build a signed token
`make_token(claim_id, decision, expires_at, key)` builds a token in the format `claim_id.decision.expires_at.signature`, where the signature is the output of `sign()` over the first three parts joined by dots.

**Test:** The test calls `make_token("EXP-0035", "approve", LATER, KEY)` and verifies the token starts with `"EXP-0035.approve."`, has exactly 3 dots (4 parts), and that `check_token()` accepts it.

### R3: Validate token form and signature
`check_token(token, key, now)` validates the token's form, signature, and expiry. It returns `(outcome, claim_id, decision)`:
- **Form validation:** The token must have exactly 4 dot-separated parts. The claim ID must match the pattern `EXP-` followed by digits. The decision must be exactly `"approve"` or `"reject"`. The expiry must be digits only. The signature must be exactly 64 hexadecimal characters.
- **Signature validation:** The signature must match `sign()` of the first three parts. Use `hmac.compare_digest()` to compare signatures, never `==`, so the comparison time doesn't leak information about how much of a forged signature matched.
- **Expiry validation:** The token is expired if `now >= expires_at`.
- **Return values:** For an invalid token (wrong form or signature mismatch), return `("invalid", "", "")`. For an expired token, return `("expired", claim_id, decision)` with the values read from the token. For a valid, unexpired token, return `("ok", claim_id, decision)`.

**Test:** The test verifies that a good token returns `("ok", ...)`, that changing any character (in the signature, decision, claim ID, or expiry) returns `("invalid", "", "")`, that a token signed with a different key is invalid, that a badly formed token (wrong number of parts, wrong patterns) is invalid, and that a token where `now >= expires_at` returns `("expired", claim_id, decision)`.

### R4: Record the decision only if the claim is still waiting
`record_decision(conn, claim_id, new_status)` records the manager's decision by updating the claim's status and setting `decided_by` to `'manager'`, but only if the claim is still in `manager_review` status. It uses a single guarded UPDATE:

```sql
UPDATE claims 
SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```

The function returns `True` if the row count is 1 (this click was first and the status changed), or `False` if the row count is 0 (another click already decided, and nothing changed). The function does not commit; `approvals.py` manages the transaction.

**Test:** The test verifies that the first call to `record_decision()` returns `True` and updates the status and `decided_by`, that a second call returns `False` and leaves the status unchanged, and that calling it on a claim not in `manager_review` status returns `False` and changes nothing.

## Guardrails

**Guardrail 1: Links cannot be forged or altered**
Every token carries an HMAC-SHA256 signature made with a secret key (32 random bytes in `data/approval.key`) that only the desk holds. Changing any character in the claim ID, decision, expiry, or signature breaks the signature and makes `check_token()` return `"invalid"`. The signature is compared with `hmac.compare_digest()`, not `==`, so the comparison time doesn't reveal how many characters matched.

**Code enforcement:** The `check_token()` function validates the token's form and then uses `hmac.compare_digest(expected_sig, actual_sig)` to check the signature. If they don't match, it returns `("invalid", "", "")`.

**Guardrail 2: Only the first click counts**
If the manager clicks Approve twice, or clicks Approve and then Reject, only the first decision is recorded. Even if two clicks arrive at exactly the same moment (concurrent requests), only one will succeed.

**Code enforcement:** The `record_decision()` function uses a single guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. The database's transaction isolation ensures that only one concurrent UPDATE can find a row with that status. The row count (1 or 0) tells the caller whether this click was first. There is no separate read-then-write, so there's no race condition.

## Success criteria

- `uv run pytest tests/test_module5.py` passes every test.
- `uv run pytest` passes every test from earlier modules.
- `uv run approvals.py list` shows a waiting claim with Approve and Reject links.
- `uv run approvals.py decide "<approve link>"` prints "Decision recorded: approved", and running the same command again prints "Decision already recorded".
- `uv run check.py` passes every line.
