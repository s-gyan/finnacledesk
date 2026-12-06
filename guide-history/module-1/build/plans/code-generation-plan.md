# Code Generation Plan - Module 1

## File: `gemini_client.py`

### Step 1: Create the retry-enabled helper function
- [x] Add `_make_gemini_call(message_text: str, system_instruction: str)` function above `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`
- [x] Add `before_sleep` callback to log retry attempts at WARNING level

**Why:** Tenacity's `@retry` decorator automatically handles retries with exponential backoff. We use `reraise=True` so that after 3 attempts, the original exception bubbles up for us to catch and convert to `GeminiAPIError`. The `before_sleep` callback lets us log each retry.

### Step 2: Implement the Gemini API call in the helper
- [x] Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why:** This follows the exact API pattern specified in the rules and matches what the tests expect.

### Step 3: Implement `call_gemini()` with timing and error handling
- [x] Record start time: `start_time = time.time()`
- [x] Wrap the helper call in try-except to catch any exception after retries fail
- [x] In the try block: call `response = _make_gemini_call(message_text, system_instruction)`
- [x] In the except block: raise `GeminiAPIError` with a brief message like "Gemini API unavailable after 3 attempts"
- [x] Record end time: `end_time = time.time()`
- [x] Calculate duration: `duration = end_time - start_time`

**Why:** We measure time around the helper call so the duration includes all retry attempts and waits, giving the user the real wall-clock time they waited.

### Step 4: Extract and format the response
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Build the usage_metadata dict: `{"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`

**Why:** The tests verify these exact field names in the returned dict. We handle empty text responses by returning an empty string as specified in FR2.

### Step 5: Return the complete result
- [x] Return dict with three keys: `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

**Why:** This is the exact structure `handler.py` expects and that the tests verify.

### Step 6: Add logging callback for retries
- [x] Define `log_retry(retry_state)` function that logs at WARNING level with attempt number
- [x] Use it in the `@retry` decorator's `before_sleep` parameter

**Why:** This satisfies FR4 (logging for diagnostics) and helps operators see when Gemini is having issues without cluttering logs on successful first attempts.

## Implementation Notes

**Tenacity retry configuration explained:**
- `stop=stop_after_attempt(3)` → try at most 3 times total (1 initial + 2 retries)
- `wait=wait_exponential(multiplier=1, min=1, max=4)` → wait 1s, 2s, 4s between attempts
- `reraise=True` → after 3 failures, raise the last exception so we can catch it
- `before_sleep=log_retry` → call our logging function before each retry wait

**Why no retry on specific exceptions:** We retry on all exceptions (the default) because for a help desk, maximum reliability matters more than failing fast on certain error types. The tests confirm this approach works.
