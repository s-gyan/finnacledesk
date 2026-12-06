# Requirement Verification Questions: Module 5

## Question 1: Signature algorithm details
The docstring for `sign()` says "HMAC-SHA256 of payload (as UTF-8) with key, as 64 lower-case hexadecimal characters." Should the payload be encoded to UTF-8 bytes before signing?

**Options:**
- A. Yes, encode the payload string to UTF-8 bytes before passing to HMAC
- B. No, pass the payload string directly to HMAC
- C. Use ASCII encoding instead
- D. Other (please describe)

**Recommended:** A — HMAC requires bytes, so the string payload must be encoded to UTF-8 first.

[Answer]: A

---

## Question 2: Token validation order
When checking a token in `check_token()`, which validation should happen first to avoid leaking information through timing?

**Options:**
- A. Check form first (claim ID pattern, decision, expiry digits, signature length), then verify signature, then check expiry
- B. Verify signature first, then check form, then check expiry
- C. Check expiry first (fastest), then form, then signature
- D. Other (please describe)

**Recommended:** A — Check cheap validations (form) before expensive ones (signature), and always check expiry after signature to avoid leaking timing info about expired tokens.

[Answer]: A

---

## Question 3: Claim ID pattern validation
The token format specifies claim IDs "look like EXP-0035". What pattern should `check_token()` accept?

**Options:**
- A. Exactly the pattern `EXP-` followed by digits (e.g., `EXP-0035`, `EXP-123`)
- B. Any string without dots (since dots are separators)
- C. Don't validate the claim ID pattern at all; let the database handle it
- D. Other (please describe)

**Recommended:** A — The docstring says "claim IDs look like EXP-0035", and the test uses that pattern, so validate it explicitly.

[Answer]: A

---

## Question 4: Decision values
The docstring mentions "approve or reject" as valid decision values. Should `check_token()` validate that the decision is exactly one of these two strings?

**Options:**
- A. Yes, reject tokens where decision is not exactly "approve" or "reject"
- B. No, accept any non-empty decision value
- C. Accept "approve", "reject", "approved", and "rejected"
- D. Other (please describe)

**Recommended:** A — The docstring says "the decision is approve or reject", and `approvals.py` only uses these two values, so validate strictly.

[Answer]: A

---

## Question 5: Handling malformed tokens in check_token
If a token doesn't have exactly 4 parts separated by dots, what should `check_token()` return?

**Options:**
- A. ("invalid", "", "") — as specified in the docstring for wrong form
- B. Raise a ValueError
- C. ("invalid", "", "approve") — with a default decision
- D. Other (please describe)

**Recommended:** A — The docstring specifies returning ("invalid", "", "") for wrong form.

[Answer]:For an expired link, return the claim ID and the decision it read. For an invalid link, return '' for both.

---

## Question 6: Row count interpretation in record_decision
After executing the guarded UPDATE, `cursor.rowcount` will be 1 if the update succeeded, or 0 if no row matched. Should the function return True for 1 and False for 0?

**Options:**
- A. Yes, return True if rowcount is 1 (this click was first), False if 0 (already decided)
- B. Return rowcount directly as an integer
- C. Raise an exception if rowcount is 0
- D. Other (please describe)

**Recommended:** A — The docstring says "Return True if this click was first", which means rowcount == 1.

[Answer]: A

---

## Assumptions

1. **HMAC library usage:** Python's `hmac` module with `hashlib.sha256` will be used for the signature, following standard library patterns.

2. **Token splitting:** Tokens will be split on dots (`.`) to extract the four parts.

3. **Expiry comparison:** A token is expired if `now >= expires_at` (at or after the expiry).

4. **Database cursor:** The `sqlite3.Connection` object passed to `record_decision()` will be used to get a cursor and execute the UPDATE statement.

5. **Status field:** The `claims` table has a `status` column, and the value `'manager_review'` indicates a claim waiting for the manager's decision.

6. **New status values:** The `new_status` parameter to `record_decision()` will be either `'approved'` or `'rejected'`, as these are the status values the manager can set.

7. **Decided_by field:** The `claims` table has a `decided_by` column that should be set to `'manager'` when recording a manager's decision.
