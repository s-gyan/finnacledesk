# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing comment "Module 3a: add the get_my_expense_claims tool below this line."

**What gets added:**
- An empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- The `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context) -> str`
- Inside the function:
  - Read asker_id from meta using `getattr(ctx.request_context.meta, "asker_id", None)`
  - Raise RuntimeError if asker_id is None
  - Log the call to stderr
  - Open and read `data/expense_claims.csv` using csv.DictReader
  - Filter claims where `employee_id == asker_id`
  - Sort by `expense_date` descending
  - Return as JSON string

**Lines added:** Approximately 35-40 lines (input model, function, logic)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3a.py`
   - 7 tests total (tool exists, sees only own claims, newest first, fields present, no inputs, no asker refused, unknown employee gets empty list)

2. **Integration checks:** 
   - `uv run tools_check.py --as E017` → should list only EXP-0033
   - `uv run tools_check.py --as E012` → should list EXP-0031, EXP-0027 in that order

3. **Linting:** `uv run check.py`
   - Verifies code quality and style

## What Will NOT Be Done

- **No changes to mcp_runtime.py:** Already handles passing asker_id in meta correctly
- **No changes to handler.py:** Part 3b (future) will integrate this tool into the agent
- **No changes to tests/test_module3a.py:** Locked test file
- **No new data files:** Use existing CSV files as-is
- **No caching layer:** Read CSV fresh each time (simple, correct for small data)
- **No employee validation:** If employee_id is unknown, return empty list (per requirements FR3)
- **No new dependencies:** Use built-in csv module only

## Work Units

This is **one unit of work:**
1. Add the tool to server.py with security guardrails enforced
2. Run all tests and verify they pass
3. Check with tools_check.py for E017 and E012
4. Verify check.py passes

The implementation is straightforward: follow the `search_handbook` pattern, enforce zero inputs, read from meta, filter and sort the CSV data.
