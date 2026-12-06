# Execution Plan: Module 5

## Files to change

### 1. `links.py` (modify)
Fill in the four functions:
- `sign()`: Use `hmac.new()` with `hashlib.sha256` to create the signature, encode the payload to UTF-8, and return the hex digest.
- `make_token()`: Join the first three parts with dots, call `sign()` on that string, and append the signature.
- `check_token()`: Split the token on dots, validate the form (4 parts, claim ID pattern, decision, expiry digits, signature hex), rebuild the payload from the first three parts, call `sign()` to get the expected signature, compare with `hmac.compare_digest()`, check expiry, and return the appropriate tuple.
- `record_decision()`: Execute a single UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'`, setting `status` and `decided_by`, and return `True` if `cursor.rowcount == 1`, else `False`.

## Tests to run

1. **Module 5 tests:** `uv run pytest tests/test_module5.py` — verify all tests pass
2. **All tests:** `uv run pytest` — verify earlier modules' tests still pass
3. **Terminal list:** `uv run approvals.py list` — verify a waiting claim appears with links
4. **Terminal decide:** `uv run approvals.py decide "<approve link>"` — verify it prints "Decision recorded: approved", then run again to verify "Decision already recorded"
5. **Quality checks:** `uv run check.py` — verify every line passes

## What I will not do

- I will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (these are given).
- I will not add any web routes or modify the database schema.
- I will not change how the secret key is stored or loaded.
- I will not add logging or print statements to the four functions.
- I will not create any extra test files unless the existing tests don't cover something critical (the locked tests are comprehensive).
