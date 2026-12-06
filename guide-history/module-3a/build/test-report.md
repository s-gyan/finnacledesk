# Test Report - Module 3a

## Unit Tests
**Command:** `uv run pytest tests/test_module3a.py`

**Result:** All 7 tests passed

```
.......                                                       [100%]
7 passed in 17.39s
```

**Tests passed:**
1. test_the_tool_exists - MCP server exposes get_my_expense_claims
2. test_an_employee_sees_only_their_own_claims - E017 sees only EXP-0033
3. test_claims_come_newest_first - E012's claims ordered EXP-0031, EXP-0027 (by expense_date desc)
4. test_each_claim_has_the_described_fields - All 8 fields present, dates in YYYY-MM-DD format
5. test_the_tool_takes_no_inputs - Input schema has no properties (zero inputs)
6. test_a_call_with_no_asker_is_refused - Error when asker_id missing from meta
7. test_an_unknown_employee_gets_no_claims - E999 gets empty list []

## Integration Tests

### E017 (one claim)
**Command:** `uv run tools_check.py --as E017`

**Result:** ✓ Lists only EXP-0033

```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    ...
  }
]
```

### E012 (two claims)
**Command:** `uv run tools_check.py --as E012`

**Result:** ✓ Lists EXP-0031 and EXP-0027 in correct order

```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    ...
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    ...
  }
]
```

Order verified: EXP-0031 (expense_date 2026-12-02) appears before EXP-0027 (expense_date 2026-11-20), confirming newest-first sort.

## Code Quality Check
**Command:** `uv run check.py`

**Result:** ✓ All 8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Security Verification

**Zero model inputs:** ✓ Tool has no parameters beyond ctx; Pydantic model is empty
**Asker from system:** ✓ Read with `getattr(ctx.request_context.meta, "asker_id", None)`
**Row-level filtering:** ✓ Only claims where employee_id matches asker_id are returned
**Error on missing asker:** ✓ Raises RuntimeError("Asker ID is required")

## Summary

All success criteria met:
1. ✓ `uv run pytest tests/test_module3a.py` - 7 passed
2. ✓ `uv run tools_check.py --as E017` - lists EXP-0033 only
3. ✓ `uv run tools_check.py --as E012` - lists only E012's claims in correct order
4. ✓ `uv run check.py` - every line PASS (8/8)

The tool is secure, complete, and ready for the student's manual verification.
