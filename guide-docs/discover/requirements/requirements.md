# Requirements — Module 4: Claim Decision Rules

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims using three finance rules, in pure Python with no AI, file access, or database queries.

## Functional Requirements

### FR1: Meal limit check (FIN-001)
The function checks the claim amount against the employee's grade-specific meal limit from the rules dictionary. A claim at or under the limit passes; a claim over the limit fails. If the grade has no limit in the dictionary, the check fails (triggering manager review, not approval).

**Test:** `test_exactly_at_the_meal_limit_passes` (₹2,500 for grade 3), `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (₹2,501 fails), `test_the_limit_depends_on_the_grade` (₹1,800 fails for grade 1, passes for grade 2), `test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade string).

### FR2: Deadline check (FIN-003)
The function compares the expense date to today's date using `datetime.date` objects. A claim at most `max_age_days` old (30 days) passes. A claim 31 or more days old is refused with decided_by "FIN-003". Date comparison is arithmetic, not text comparison.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: Duplicate check (FIN-008)
The function builds a set of `(normalized_vendor, date)` pairs from `earlier_claims` once at the start. Vendor names are normalized: stripped of leading/trailing spaces, internal spaces collapsed to one, and compared case-insensitively. If the current claim's `(vendor, expense_date)` pair is in the set, the claim is refused with decided_by "FIN-008". A duplicate takes precedence over a deadline failure.

**Test:** `test_a_duplicate_is_refused_by_fin_008` ("Cafe  Aroma " matches "CAFE AROMA"), `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`.

### FR4: Return structure
The function returns a dictionary with three keys:
- `"decision"`: one of "approved", "refused", or "manager_review"
- `"decided_by"`: "AUTO-001" if approved, "FIN-003" or "FIN-008" if refused, "" if manager review
- `"checks"`: a list of three dicts (FIN-001, FIN-003, FIN-008 in that order), each with `rule_id`, `name`, `checked` (a string describing what was compared), and `passed` (True/False)

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`.

## Guardrails

**G1: Code decides, not AI.** `decide_claim()` contains no AI call, no file read, no database query, no system clock. Everything it needs arrives as arguments. This makes the function deterministic: the same inputs always produce the same decision, which is essential for auditing and testing financial logic.

**G2: Fail safe.** Anything unclear goes to "manager_review", never to "approved". Examples: a grade with no limit, a negative amount (if that ever arrives), or any input that doesn't fit the expected shape. The function never guesses.

**G3: Refusal precedence.** A duplicate (FIN-008) is refused immediately, even if the claim also fails the deadline (FIN-003). A claim past the deadline is refused as FIN-003. Only if all three rules pass does the claim reach "approved".

**G4: Pure function.** The function has no side effects: it doesn't write files, log to a database, or modify its arguments. This makes it safe to call in any context, including tests.

## How Each Requirement Will Be Tested

- **FR1:** Run `pytest tests/test_module4.py::test_exactly_at_the_meal_limit_passes` and the three related tests. Check that amounts at the limit pass, amounts over fail, and unknown grades trigger manager review.
- **FR2:** Run `pytest tests/test_module4.py::test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003`. Check that date arithmetic (not string comparison) is used.
- **FR3:** Run `pytest tests/test_module4.py::test_a_duplicate_is_refused_by_fin_008` and the related tests. Verify that vendor normalization (case, spaces) works and that the duplicate check is a set lookup.
- **FR4:** Run `pytest tests/test_module4.py::test_a_claim_that_passes_all_three_rules_is_approved` and check that the return dict has the expected shape, with all three checks present and descriptive "checked" strings.
- **Full suite:** Run `uv run pytest tests/test_module4.py` to pass all 12 tests, then `uv run pytest` to confirm no regression in earlier modules.
- **Integration:** Run `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, expecting "Approved automatically (AUTO-001)".
- **Code quality:** Run `uv run check.py` to verify formatting and linting.
