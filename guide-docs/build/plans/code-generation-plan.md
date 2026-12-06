# Code Generation Plan - Module 3a

## Implementation Steps

### Step 1: Read the Current Server File
- [x] Read `finnacle_mcp_server/server.py` to locate the insertion point (after the Module 3a comment)

### Step 2: Add the Empty Input Model
- [x] Add `GetMyExpenseClaimsInput` class (empty Pydantic BaseModel with no fields)
- [x] Place it right before the tool function, following the pattern of `SearchHandbookInput`

### Step 3: Add the Tool Function Signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `get_my_expense_claims(ctx: Context) -> str`
- [x] No other parameters beyond ctx (enforces zero inputs)

### Step 4: Write the Tool's Docstring
- [x] State it returns a JSON array of expense claims
- [x] List all 8 fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- [x] Specify date format (YYYY-MM-DD) and amount format (integer in rupees)
- [x] Explicitly state: "Takes no input"

### Step 5: Read Asker ID from Meta
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Add error check: if asker_id is None, raise `RuntimeError("Asker ID is required")`

### Step 6: Add Logging
- [x] Add `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 7: Read and Filter CSV Data
- [x] Import csv at the top of the file
- [x] Import Path from pathlib at the top (for constructing the data file path)
- [x] Open `data/expense_claims.csv` using `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Use `csv.DictReader` to read all rows
- [x] Filter: keep only rows where `row["employee_id"] == asker_id`

### Step 8: Sort Claims by Date
- [x] Sort the filtered claims by `expense_date` in descending order (newest first)
- [x] Use `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

### Step 9: Return JSON
- [x] Convert the sorted list to JSON using `json.dumps(claims, ensure_ascii=False)`
- [x] Return the JSON string

### Step 10: Verify Code Against Checklist
- [x] Confirm asker read with getattr() on meta object
- [x] Confirm Pydantic model has no fields
- [x] Confirm tool description is complete
- [x] Confirm no print() statements (only logger to stderr)
- [x] Confirm mcp version unchanged (1.30.0)

### Step 11: Run Unit Tests
- [x] Run `uv run pytest tests/test_module3a.py`
- [x] Verify all 7 tests pass

### Step 12: Run Integration Checks
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
- [x] Run `uv run tools_check.py --as E012` and verify EXP-0031, EXP-0027 appear in that order

### Step 13: Run Code Quality Check
- [x] Run `uv run check.py`
- [x] Verify every line passes
