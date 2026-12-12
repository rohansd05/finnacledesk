# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to connect FinnacleDesk to Google's Gemini API. The function sends a question to Gemini, receives the answer with accurate token counts (the numbers that determine API cost), and retries automatically if Gemini is temporarily unavailable.

## Functional Requirements

### FR1: Send question to Gemini and return the answer
The function accepts two parameters: the user's message text and a system instruction (which tells Gemini its role). It calls Gemini's API using `genai.Client` with the API key from the `.env` file, sends both parameters, and returns a dictionary containing:
- `reply`: the answer text from Gemini (empty string if Gemini returns no text)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, and `total_tokens` read from the response
- `duration`: the time in seconds the call took (a float)

**Test:** `test_it_returns_the_answer` checks the reply text. `test_it_sends_the_question_and_the_instruction` verifies the correct parameters are sent to the API.

### FR2: Return real token counts, never estimated
The token counts come directly from the response's `usage_metadata` attribute (`prompt_token_count`, `candidates_token_count`, `total_token_count`). These exact numbers are what Google charges for and what LangSmith uses to calculate cost. The function never calculates or estimates token counts.

**Test:** `test_it_returns_the_real_token_counts` verifies the returned dict contains the exact counts from the response object.

### FR3: Retry failed calls automatically
If the API call fails (any exception), the function waits and tries again. It makes at most 3 attempts total, waiting longer each time (1 second before the first retry, then 2 seconds). After 3 failed attempts, it raises `GeminiAPIError` with the message "Gemini API unavailable after 3 attempts".

**Test:** `test_a_failure_is_retried` confirms that one failure leads to a second attempt that succeeds. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising the error.

### FR4: Measure total elapsed time
The duration includes all retry attempts and wait times between them. The timer starts before the first attempt and stops when a response arrives.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

## Guardrails

### G1: API key security
The API key is read from `os.getenv("GEMINI_API_KEY")` only. The function never prints, logs, or writes the key to any file. The key remains in `.env` only.

**Enforcement:** Code uses `os.getenv()` directly in the client constructor. No logging of the key or client object. The finish checklist includes a grep command that searches staged files for API key patterns.

### G2: Preserve existing integration
The `@traceable` decorator above the function must not be changed. This decorator sends call metadata to LangSmith (a monitoring tool). It reads token counts from the dict's `usage_metadata` field.

**Enforcement:** The code generation plan explicitly states the decorator line stays unchanged. The checklist verifies this.

### G3: Use specified libraries and configuration
The retry logic uses tenacity with exactly `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. The API call uses the given `MODEL_NAME` constant and the structure shown in the task rules.

**Enforcement:** Code uses only the specified parameters. The checklist confirms the retry configuration and API call structure match requirements.

## Success Criteria

The module is complete when:

1. `uv run pytest tests/test_module1.py` shows all tests pass (the live test is skipped by default)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply and token counts all greater than zero
3. `uv run check.py` outputs PASS for every check line

Each criterion is verified by running the command and quoting the actual output.

