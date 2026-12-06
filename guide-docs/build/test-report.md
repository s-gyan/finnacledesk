# Test Report - Module 2

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ All tests passed

```
======================================= test session starts =======================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\gyanu\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                                 collected 7 items                                                                                  
tests\test_module2.py ......s                                                                [100%]
================================== 6 passed, 1 skipped in 9.58s ===================================
```

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` - Verified 12 rules extracted
- `test_each_rule_has_its_id_title_and_text` - Verified FIN-001 structure and boundaries
- `test_the_closest_rule_comes_first` - Verified semantic search with fake embedder
- `test_passages_are_best_first_with_all_their_fields` - Verified score ordering and fields
- `test_only_rule_ids_the_search_found_are_kept` - Verified filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source` - Verified end-to-end filtering

**Test skipped:**
- `test_live_the_meal_question_finds_fin_001` - Requires RUN_LIVE=1 (optional live test)

## Index Building

**Command:** `uv run build_index.py`

**Result:** ✅ Success

**Key output:**
```
- Rules indexed: 12
```

**Full final output:**
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

## Integration Test 1: Real Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ Success - Cites FIN-001 only

**Reply excerpt:**
```json
{
  "reply": "Your meal limit depends on your grade, as set out in HR-017 (FIN-001):\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "source": "FinWorks Finance Policy",
      "score": 0.72
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.72
  }
}
```

**Verification:** Reply mentions FIN-001, citations list contains only FIN-001. ✅

## Integration Test 2: Made-up Rule

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ Success - No citation for FIN-099

**Reply excerpt:**
```json
{
  "reply": "The handbook passages provided do not contain information about rule FIN-099. If you have questions regarding rules not covered in the handbook, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Verification:** No "citations" field present. FIN-099 filtered out completely. ✅

## Validation Checks

**Command:** `uv run check.py`

**Result:** ✅ 8/8 checks passed

**Summary:**
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**All checks:**
1. PASS: All .env settings have values
2. PASS: GET / returns the chat page
3. PASS: GET /api/employees returns staff list
4. PASS: POST /api/chat returns reply, steps, usage
5. PASS: Gemini answers test question
6. PASS: LangSmith tracing is configured
7. PASS: handle() returns a reply
8. PASS: Handbook index exists

## Summary

All five success criteria met:
1. ✅ Unit tests pass (6 passed, 1 skipped)
2. ✅ Index builds with "Rules indexed: 12"
3. ✅ Meal question cites FIN-001 only
4. ✅ FIN-099 (made-up rule) has no citation
5. ✅ All validation checks pass

**How the RAG system works:**

1. **Parse:** `split_into_rules()` extracts 12 rules from the handbook using regex to find headings and slice text between them
2. **Search:** `search()` converts the question to a vector, queries Chroma for the 5 closest rule passages, and returns them with similarity scores (0 to 1)
3. **Filter:** `found_rule_ids()` keeps only rule IDs that appear in both Gemini's reply AND the search results, preventing made-up rules from becoming sources
4. **Cite:** Handler builds citations from the filtered list and shows confidence based on how well the passages matched

The key guardrail is the set membership test in `found_rule_ids()`: only IDs in the search results can become citations.
