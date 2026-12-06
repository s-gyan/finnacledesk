# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims. The tool enforces data privacy: an employee sees only their claims, never another employee's, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Personal Claims Retrieval
The tool returns all expense claims for the employee who is asking, as a JSON array. Each claim includes these eight fields from `data/expense_claims.csv`: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (integer, in rupees), `status`, `decided_by`, `submitted_on`. Dates are in YYYY-MM-DD format.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033.

### FR2: Newest First Ordering
Claims are sorted by `expense_date` descending (most recent expense first).

**Test:** `test_claims_come_newest_first` verifies E012's two claims arrive as ["EXP-0031", "EXP-0027"], where EXP-0031's expense_date (2026-12-02) is after EXP-0027's (2026-11-20).

### FR3: Empty Result for No Claims
If the employee has no claims (or the employee_id is unknown), return an empty list `[]`.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies E999 gets `[]`.

### FR4: Complete Field Set
Every claim must have all eight fields as described in FR1.

**Test:** `test_each_claim_has_the_described_fields` checks that the claim has the required fields and that dates are formatted correctly (YYYY-MM-DD).

## Security Guardrails

### SG1: Zero Model-Controlled Inputs
The tool accepts **no inputs at all**. The AI model cannot name an employee in the tool's arguments. This is enforced by a Pydantic model with zero fields.

**How enforced:** An empty Pydantic class `GetMyExpenseClaimsInput(BaseModel)` with no field definitions validates the (empty) input. The tool signature accepts only `ctx: Context`.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

### SG2: Asker ID from System Only
Who is asking comes from `ctx.request_context.meta.asker_id`, set by `mcp_runtime.py` before the tool runs. The tool reads it with `getattr(ctx.request_context.meta, "asker_id", None)` because meta is an object, not a dictionary.

**How enforced:** The tool's first step is to read the asker_id from meta. If it's None, the tool raises `RuntimeError("Asker ID is required")` and stops before reading any data.

**Test:** `test_a_call_with_no_asker_is_refused` verifies that a call with no meta.asker_id fails with an error mentioning "asker".

### SG3: Row-Level Filtering
Only rows where `employee_id == asker_id` are returned. The CSV is read fresh for each call, filtered in Python using csv.DictReader.

**How enforced:** After reading all rows from the CSV, a list comprehension `[row for row in rows if row["employee_id"] == asker_id]` keeps only the matching claims.

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` both verify that the employee_id in every returned claim matches the asker.

## Technical Requirements

### TR1: Implementation Location
Add the tool to `finnacle_mcp_server/server.py` after the comment "Module 3a: add the get_my_expense_claims tool below this line."

### TR2: Tool Description
Write the tool's docstring for the AI model: what it returns (a JSON array of expense claims), each field and its format (dates as YYYY-MM-DD, amounts as integers in rupees), and explicitly state that it takes no input.

### TR3: Logging
Log to stderr only, using the existing `logger` instance: `logger.info("get_my_expense_claims called by %s", asker_id)`. Never print to stdout; it breaks the MCP protocol.

### TR4: Library Versions
Use mcp==1.30.0 as pinned in pyproject.toml. Use Python's built-in csv module (no new dependency).

## Success Criteria

The module passes when:
1. `uv run pytest tests/test_module3a.py` - all 7 tests pass
2. `uv run tools_check.py --as E017` lists EXP-0033 only
3. `uv run tools_check.py --as E012` lists EXP-0031 and EXP-0027 only
4. `uv run check.py` passes every line
