# Requirements Verification Questions — Module 4

## Question 1: Duplicate detection timing
When FIN-008 finds a duplicate, should that decision be final even if the claim also fails FIN-003 (past deadline)?

**Options:**
- A. Yes, FIN-008 wins (a duplicate is always refused as a duplicate)
- B. No, the deadline check should come first
- C. Report both failures
- D. Other (please describe)

**Recommended:** A — The test `test_a_duplicate_wins_over_the_deadline` shows FIN-008 takes precedence. This makes sense: a duplicate is a stronger signal of fraud than a late claim.

[Answer]: A

## Question 2: Grade validation
If an employee's grade is not in the meal_limit dictionary (for example grade "" or "4"), what should decide_claim return?

**Options:**
- A. "manager_review" with decided_by "" (treat it as unclear, not an approval)
- B. "refused" with decided_by "FIN-001"
- C. Use a default limit of ₹1,500
- D. Other (please describe)

**Recommended:** A — The docstring says "anything not clearly fine goes to manager_review, never to approved". An unknown grade is not clearly fine.

[Answer]: A

## Question 3: Exact date boundary
A claim that is exactly 30 days old should pass FIN-003. A claim that is 31 days old should be refused. Is this correct?

**Options:**
- A. Yes, 30 days passes, 31 days fails
- B. No, 30 days should fail (only 0-29 passes)
- C. Other (please describe)

**Recommended:** A — The test `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003` confirm this.

[Answer]: A

## Question 4: Vendor normalization details
When comparing vendors, we strip capitals and extra spaces. Should we also strip leading/trailing spaces?

**Options:**
- A. Yes, strip all leading, trailing, and collapse internal spaces, then compare case-insensitively
- B. No, only collapse internal spaces
- C. Other (please describe)

**Recommended:** A — The test shows "Cafe  Aroma " (with trailing space) matching "CAFE AROMA". Stripping and normalizing makes the match robust.

[Answer]: A

## Question 5: Return value structure
Each check in the "checks" list must include "checked" (what was compared) and "passed" (True/False). Should "checked" describe the values being compared, or just the rule?

**Options:**
- A. Describe the values, like "₹2,501 against the limit of ₹2,500 for grade 3"
- B. Just the rule name, like "Meal limit for grade 3"
- C. Other (please describe)

**Recommended:** A — The test `test_each_check_says_what_was_compared` checks that "checked" exists and is truthy. Showing the actual values makes the decision auditable.

[Answer]: A

---

## Assumptions

1. **Date format in earlier_claims:** The `expense_date` field in `earlier_claims` will be a string in "YYYY-MM-DD" format, matching what the tests use.

2. **Amount is always a number:** The `amount` field in `claim` will be a number (int or float), not a string.

3. **Rules structure is fixed:** The `rules` argument will always have the shape `{"meal_limit": {grade: amount, ...}, "max_age_days": int}`.

4. **Earlier_claims is a list:** Even if empty, `earlier_claims` will be a list, not None.

5. **Order of checks matters:** The three checks should appear in the order FIN-001, FIN-003, FIN-008 in the returned "checks" list, as shown in the test.

6. **Vendor field always exists:** Every claim and earlier_claim will have a "vendor" field (may be empty string, but not missing).
