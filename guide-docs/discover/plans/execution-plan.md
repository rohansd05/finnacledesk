# Execution Plan - Module 1: The Gemini Call

## Overview
This module adds one function body to connect FinnacleDesk to Gemini. Only `gemini_client.py` changes; all other files stay as given.

## Files to Change

### 1. `gemini_client.py` - Add the function body (lines 32-40, approximately)
**Current state:** The function raises `NotImplementedError`.

**Changes:** Replace the `raise NotImplementedError()` line with the implementation:
- Create a Gemini client using the API key from environment
- Wrap the API call in a retry decorator (tenacity) that allows 3 attempts with exponential backoff
- Measure total elapsed time from start to finish
- Call `client.models.generate_content()` with the model name, message, and system instruction
- Extract the reply text and token counts from the response
- Return a dictionary with `reply`, `usage_metadata`, and `duration`
- If all retries fail, raise `GeminiAPIError`

**Why only this file:** The task specifies that the imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` decorator are already correct. Only the function body is missing.

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` is locked and contains all required tests:
- `test_it_returns_the_answer` - verifies the reply comes back
- `test_it_returns_the_real_token_counts` - checks token counts match the response
- `test_it_sends_the_question_and_the_instruction` - confirms correct API parameters
- `test_it_reports_how_long_the_call_took` - validates duration is present
- `test_a_failure_is_retried` - ensures one failure leads to retry
- `test_it_gives_up_after_three_attempts` - confirms exactly 3 attempts before giving up
- `test_live_gemini_answers` - optional live test with real API (requires RUN_LIVE=1)

## Tests to Run

After writing the code:
1. **Unit tests:** `uv run pytest tests/test_module1.py` - should show 6 passed, 1 skipped
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - should print JSON with reply and token counts
3. **Full verification:** `uv run check.py` - should show all 7 checks passing
4. **Route test:** Use TestClient to POST to `/api/chat` with a test message - should return reply, steps, and usage

## What We Will Not Do

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` stay exactly as they are
- **No new error handling in handler:** The handler already converts `GeminiAPIError` to a friendly message; no changes needed there
- **No async implementation:** The function is synchronous, as the existing code expects
- **No conversation history:** Module 1 handles single messages only; history comes in Module 3
- **No image support:** Module 1 is text-only; the handler already rejects images
- **No additional logging:** Based on your answer to Q6, the function doesn't log retry attempts; the handler logs the final result
- **No validation of API key:** The key is assumed to exist; `check.py` validates it before the app runs
- **No custom retry logic:** Use tenacity's decorators as specified in the requirements

## Estimated Scope

This is one small unit of work: implementing one function body of approximately 15-20 lines, then verifying with existing tests.

