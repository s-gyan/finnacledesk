# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Changes:**
- Create a helper function `_make_gemini_call()` decorated with tenacity's `@retry` to handle the actual API call with automatic retry logic
- In `call_gemini()`, record start time, call the helper, record end time, and return the formatted result dict
- Extract token counts from the response's `usage_metadata` attributes
- Handle empty responses by returning empty string for reply
- Log retry attempts at WARNING level
- Raise `GeminiAPIError` after all retries fail

**Why a helper function:** The `@traceable` decorator is already on `call_gemini()`, so we apply tenacity's `@retry` to a separate helper function. This way LangSmith sees the full timing including retries, while tenacity handles the retry logic cleanly.

## Tests to Run

### Automated Tests
1. **`uv run pytest tests/test_module1.py`** - Runs all 7 tests (6 with fake Gemini, 1 live test skipped by default):
   - Returns the answer text
   - Returns real token counts from response
   - Sends correct model, message, and system instruction
   - Reports duration as a number
   - Retries on failure
   - Gives up after 3 attempts
   - Live test (skipped unless `RUN_LIVE=1`)

2. **`uv run check.py`** - Validates the implementation against module requirements

### Manual Tests
3. **`uv run ask.py "What is FinnacleDesk?" --as E012`** - CLI test with real Gemini API to verify:
   - Gets a real reply from Gemini
   - Shows token counts > 0
   - Completes without errors

4. **`POST /api/chat` via web UI** - Chat page test to verify end-to-end flow:
   - Open `ui/index.html` in browser
   - Start server with `uv run main.py`
   - Send a message through the chat interface
   - Verify reply appears with token usage

## What We Will NOT Do

- ❌ Modify `handler.py`, `main.py`, `ask.py`, `check.py`, or any files in `ui/`
- ❌ Change the locked test file `tests/test_module1.py`
- ❌ Modify imports, `MODEL_NAME`, `GeminiAPIError`, or the `@traceable` decorator in `gemini_client.py`
- ❌ Change library versions in `pyproject.toml`
- ❌ Add new dependencies
- ❌ Add logging configuration (already set up in the file)
- ❌ Create additional test files (the existing tests are sufficient; we can add extra tests later if needed)

## Implementation Order

1. Create `_make_gemini_call()` helper with `@retry` decorator
2. Implement the API call inside the helper using `genai.Client` and `generate_content`
3. Add logging for retries and errors
4. Fill in `call_gemini()` to measure duration, call helper, format response
5. Run tests and verify all pass
6. Test manually with CLI and check script
