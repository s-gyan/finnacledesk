# Requirement Verification Questions - Module 3a

## Q1: CSV Reading Approach
The tool needs to read `data/expense_claims.csv`. Which approach should we use?

**Options:**
- A) Use Python's built-in `csv.DictReader` (simple, no extra dependencies)
- B) Use pandas `read_csv()` (more features but adds dependency)
- C) Create a dedicated data access module that caches the CSV
- D) Other (please describe)

**Recommended:** A - csv.DictReader matches the project's simple data layer and needs no new dependency.

[Answer]:Use Python's built-in `csv.DictReader`

---

## Q2: Error Handling for Missing Asker
When `asker_id` is None (missing from meta), how should the tool respond?

**Options:**
- A) Raise a RuntimeError with message "Asker ID is required"
- B) Raise a ValueError with a descriptive message
- C) Return an empty list (fail silently)
- D) Other (please describe)

**Recommended:** A - RuntimeError is appropriate for a system-level failure (missing required context), and the test expects the error message to mention "asker".

[Answer]:Raise a RuntimeError with message "Asker ID is required"

---

## Q3: Date Sorting for "Newest First"
The test expects claims "newest first". Which date field should determine order?

**Options:**
- A) `submitted_on` (when the employee submitted the claim)
- B) `expense_date` (when the expense occurred)
- C) Sort by claim_id descending (assuming higher IDs are newer)
- D) Other (please describe)

**Recommended:** A - `submitted_on` is the natural timestamp for "when did this claim arrive" and matches banking/finance practices.

[Answer]:`expense_date` (when the expense occurred)

---

## Q4: Empty Result for Unknown Employee
When an employee exists in employees.csv but has no claims, or when the employee_id is completely unknown (like E999), what should the tool return?

**Options:**
- A) Empty list `[]` in both cases
- B) Empty list for no claims, error for unknown employee
- C) Return a JSON object with a message field
- D) Other (please describe)

**Recommended:** A - The test `test_an_unknown_employee_gets_no_claims` expects `[]`. Simple and safe: no claims means empty list, regardless of whether the employee exists.

[Answer]:Empty list `[]` in both cases

---

## Q5: Amount Field Format
The CSV has amounts like `650` and `4200`. How should these appear in the JSON?

**Options:**
- A) As integers: `"amount": 4200`
- B) As floats with two decimals: `"amount": 4200.00`
- C) As integers, with the description clarifying they are in rupees
- D) Other (please describe)

**Recommended:** C - Keep the CSV's integer format, document in the tool description that amounts are in rupees. Simple and matches the source data.

[Answer]:As integers, with the description clarifying they are in rupees

---

## Q6: Logging Content
What should the tool log to stderr?

**Options:**
- A) Only "get_my_expense_claims called by {asker_id}" like search_handbook does
- B) Also log how many claims were found
- C) Log each claim_id being returned
- D) Other (please describe)

**Recommended:** A - Follow the existing pattern exactly. The tool's output is what matters; verbose logging isn't needed for this simple query.

[Answer]: Only "get_my_expense_claims called by {asker_id}" like search_handbook does

---

## Assumptions

1. **CSV file exists and is readable**: The tool will not handle FileNotFoundError specially; if the CSV is missing, let the error propagate (this is a configuration/deployment issue, not a user error).

2. **CSV format is stable**: The columns in `data/expense_claims.csv` won't change. The tool reads all eight fields as given.

3. **No pagination needed**: All of an employee's claims fit in one response. The test data shows 1-2 claims per employee, so this is reasonable.

4. **Case-sensitive employee IDs**: "E017" and "e017" are different. The CSV uses uppercase IDs like E012, E017.

5. **No date validation**: If `expense_date` or `submitted_on` has an invalid format in the CSV, the tool returns it as-is. The CSV is trusted internal data.
