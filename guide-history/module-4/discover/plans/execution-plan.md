# Execution Plan — Module 4

## Files to change

### claim_rules.py
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules. The function signature and docstring remain unchanged.

**Changes:**
1. Build a set of (normalized_vendor, date) pairs from `earlier_claims` for duplicate detection
2. Implement FIN-001: check claim amount against the meal limit for the employee's grade
3. Implement FIN-003: check that the expense is at most 30 days old using date arithmetic
4. Implement FIN-008: check that the (vendor, date) pair is not in the earlier claims set
5. Return the decision dict with "decision", "decided_by", and "checks" keys

## Tests to run

### Unit tests
`uv run pytest tests/test_module4.py` — all 12 tests in the locked test file must pass.

### Regression tests
`uv run pytest` — all tests from earlier modules (Module 1, 2, 3a) must still pass.

### Integration test
1. `uv run ask.py --receipt receipts/RC-14.png --as E012` — submit a receipt
2. `uv run ask.py "Yes, file it" --as E012` — confirm the claim
3. Expected result: "Approved automatically (AUTO-001)"

This tests the full flow: receipt reading (Module 3a), the new decision logic (Module 4), and the desk's AUTO-001 guardrails in `claim_decision.py`.

### Code quality
`uv run check.py` — formatting, imports, and linting must all pass.

## What will not be done

- No changes to `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or any other given files
- No changes to `tests/test_module4.py` (it is locked)
- No logging, error handling, or input validation beyond what the tests require (the function assumes well-formed inputs; `claim_decision.py` handles validation)
- No optimization beyond the required set-based duplicate lookup (the function is called once per claim, so simplicity matters more than speed)
- No additional rules or checks (AUTO-001 guardrails are in `claim_decision.py`, not in `decide_claim()`)

## Scope
This is one unit of work: fill in one function (`decide_claim`) in one file (`claim_rules.py`), with no dependencies on other modules or external libraries beyond Python's standard library `datetime`.
