# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send a question to Google's Gemini AI, get the answer back with accurate token counts, and retry automatically when the API is temporarily unavailable.

## Functional Requirements

### FR1: Call Gemini API
Call Gemini using the Google GenAI SDK with:
- `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to authenticate
- `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return answer with real token counts
Return a dict containing:
- `reply`: the text from the response (empty string `""` if Gemini returns no text)
- `usage_metadata`: dict with `input_tokens`, `output_tokens`, `total_tokens` read from the response's `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, `usage_metadata.total_token_count`
- `duration`: total wall-clock time in seconds from start to finish, including any retries and waits

**Test:** `test_it_returns_the_answer` checks the reply text, and `test_it_returns_the_real_token_counts` verifies the token counts come from the response, not made-up numbers. `test_it_reports_how_long_the_call_took` checks duration is a number >= 0.

### FR3: Retry on failure with exponential backoff
If the API call fails (any exception), retry up to 3 attempts total (1 initial + 2 retries), waiting longer between each retry using exponential backoff: minimum 1 second, maximum 4 seconds, multiplier 1 (tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`).

After all 3 attempts fail, raise `GeminiAPIError` with a brief error message.

**Test:** `test_a_failure_is_retried` checks that one failure leads to a successful second attempt. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising `GeminiAPIError`.

### FR4: Logging for diagnostics
Log retry attempts at WARNING level so operators can see when Gemini is having issues, but don't log successful first attempts at INFO to avoid log clutter.

**Test:** Manual verification during development; the automated tests don't check logs.

## Guardrails

### G1: API key security
The GEMINI_API_KEY must only be read from the `.env` file via `os.getenv()`. It must never be:
- Printed to stdout or stderr
- Written to any file
- Logged at any level
- Included in error messages

**How enforced:** Code uses `os.getenv("GEMINI_API_KEY")` and passes it directly to the client. The finish checklist includes a key-leak check: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing in staged files.

### G2: Don't modify given code
The given files remain unchanged:
- `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`
- `tests/test_module1.py` (locked test file)
- The imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` decorator in `gemini_client.py`
- Library versions in `pyproject.toml`

**How enforced:** Code review and execution plan specify only `call_gemini()` body changes. The checklist verifies these files are unchanged.

### G3: Preserve LangSmith tracing
The `@traceable` decorator above `call_gemini()` must remain in place and unmodified so LangSmith can record each AI call with its model, tokens, and cost.

**How enforced:** Code review confirms the decorator line stays intact. The decorator reads token counts from the returned `usage_metadata` dict.

## Success Criteria

The module is complete when:
1. All tests pass: `uv run pytest tests/test_module1.py` (live test skipped)
2. CLI works with real Gemini: `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with token counts > 0
3. All checks pass: `uv run check.py`
4. No API keys in staged files: the key-leak check at Finish finds nothing
