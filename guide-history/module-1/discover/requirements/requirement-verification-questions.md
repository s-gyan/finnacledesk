# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on different error types
When a Gemini API call fails, should we retry on **all exceptions** or only on specific network/rate-limit errors?

**Options:**
- A. Retry on all exceptions (RuntimeError, network errors, rate limits, etc.)
- B. Only retry on specific error types like 503, 429, network timeouts
- C. Only retry on RuntimeError (as shown in the test)
- D. Other (please describe)

**Recommended:** A - The tests show RuntimeError being retried, and for a help desk we want maximum reliability, so retrying all failures makes sense. The user will get a friendly error only after all 3 attempts fail.

**Why:** This matches the test expectations and gives the most reliable service.

[Answer]: Retry on all exceptions (RuntimeError, network errors, rate limits, etc.)

---

## Question 2: What to return when Gemini returns empty text?
If Gemini's response has no text (empty string or None), what should `call_gemini()` return?

**Options:**
- A. Return `{"reply": ""}` with an empty string
- B. Raise GeminiAPIError because we got no answer
- C. Return a default message like "I couldn't generate a response"
- D. Other (please describe)

**Recommended:** A - Return empty string. The docstring says `reply: the answer's text ("" if there is none)`, so an empty reply is valid.

**Why:** The docstring explicitly handles this case and the calling code can deal with empty strings.

[Answer]: Return `{"reply": ""}` with an empty string

---

## Question 3: Should duration include retry wait times?
When measuring how long the call took, should we include the time spent waiting between retries?

**Options:**
- A. Yes, include all time from start to successful response (including retry waits)
- B. No, only count the actual API call time for the successful attempt
- C. Count API call time but not retry wait time
- D. Other (please describe)

**Recommended:** A - Include everything. This tells the user (and LangSmith) the real wall-clock time they waited for an answer.

**Why:** From the user's perspective, they care about total waiting time, not just the API's processing time.

[Answer]:Include everything. This tells the user (and LangSmith) the real wall-clock time they waited for an answer.

---

## Question 4: Logging during retries
Should we log each retry attempt for debugging?

**Options:**
- A. Yes, log each attempt at INFO level
- B. Yes, log each retry (not the first attempt) at WARNING level
- C. No, stay silent and only log the final success or failure
- D. Other (please describe)

**Recommended:** B - Log retries at WARNING level so operators can see when Gemini is struggling, but don't clutter logs on the first attempt.

**Why:** Helps diagnose intermittent issues without making every successful call noisy.

[Answer]:B - Log retries at WARNING level so operators can see when Gemini is struggling, but don't clutter logs on the first attempt.

---

## Assumptions

I'm assuming:

1. **The API key is already set up correctly** in `.env` as `GEMINI_API_KEY`, since the check script and tests reference it.

2. **The tenacity decorator should be applied directly to a helper function**, not to `call_gemini()` itself, because `call_gemini()` already has the `@traceable` decorator and we want LangSmith to see the full timing including retries.

3. **Token counts must come from the response object**, specifically from `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, and `usage_metadata.total_token_count` (this is explicit in the tests and rules).

4. **The wait times between retries follow exponential backoff**, starting at 1 second minimum, up to 4 seconds maximum, with a multiplier of 1 (tenacity's `wait_exponential(multiplier=1, min=1, max=4)`).

5. **After 3 failed attempts**, we raise `GeminiAPIError` with a brief error message (not the full stack trace) so `handler.py` can convert it to a friendly user message.

6. **The response object has a `.text` attribute** for the answer, based on the test's fake response structure (`SimpleNamespace(text="Hello from Gemini.", usage_metadata=usage)`).

Please review and provide your answers to the questions above, or tell me if any assumptions need adjustment.
