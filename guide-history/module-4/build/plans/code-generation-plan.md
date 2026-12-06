# Code Generation Plan — Module 4

## Steps

- [x] **Step 1:** Import `datetime.date` at the top of `claim_rules.py` (the only import needed)

- [x] **Step 2:** Create a helper function `_normalize_vendor(vendor: str) -> str` that strips leading/trailing spaces, collapses internal whitespace to single spaces, and converts to lowercase for case-insensitive comparison

- [x] **Step 3:** Build a set `earlier_set` of `(normalized_vendor, expense_date)` tuples from `earlier_claims` at the start of `decide_claim()` using a set comprehension

- [x] **Step 4:** Parse the claim's `expense_date` string to a `date` object using `date.fromisoformat()`

- [x] **Step 5:** Initialize the three check dictionaries with rule_id, name, checked (placeholder), and passed (placeholder) in a list `checks`

- [x] **Step 6:** Implement FIN-001 (meal limit check):
  - Get the limit for the employee's grade from `rules["meal_limit"].get(claim["grade"])`
  - If no limit found, mark check as failed
  - Otherwise compare `claim["amount"]` to the limit
  - Update the check's "checked" string with the actual values compared
  - Update the check's "passed" boolean

- [x] **Step 7:** Implement FIN-003 (deadline check):
  - Calculate age in days: `(today - expense_date).days`
  - Check if age <= `rules["max_age_days"]`
  - Update the check's "checked" string with the age and limit
  - Update the check's "passed" boolean

- [x] **Step 8:** Implement FIN-008 (duplicate check):
  - Normalize the claim's vendor
  - Check if `(normalized_vendor, claim["expense_date"])` is in `earlier_set`
  - Update the check's "checked" string
  - Update the check's "passed" boolean

- [x] **Step 9:** Determine the decision based on check results:
  - If FIN-008 failed (duplicate): return "refused" with decided_by "FIN-008"
  - Else if FIN-003 failed (deadline): return "refused" with decided_by "FIN-003"
  - Else if FIN-001 failed (meal limit): return "manager_review" with decided_by ""
  - Else all passed: return "approved" with decided_by "AUTO-001"

- [x] **Step 10:** Return the result dictionary with "decision", "decided_by", and "checks" keys

- [x] **Step 11:** Run `uv run pytest tests/test_module4.py` and verify all 12 tests pass

- [x] **Step 12:** Run `uv run pytest` to verify no regression in earlier modules

- [x] **Step 13:** Run the integration test with RC-14.png

- [x] **Step 14:** Run `uv run check.py` to verify code quality
