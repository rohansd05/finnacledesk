# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Add the retry decorator to call_gemini()
- [x] Add `@retry` decorator from tenacity above the function definition (below the existing `@traceable` line)
- [x] Configure with `stop=stop_after_attempt(3)` - this limits to 3 total attempts
- [x] Configure with `wait=wait_exponential(multiplier=1, min=1, max=4)` - this waits 1s, then 2s between retries
- [x] The decorator will automatically catch any exception and retry

**Why first:** The retry decorator wraps the whole function, so it goes on before the function body is written.

**Technical detail:** Tenacity's `@retry` decorator catches exceptions thrown by the function and retries based on the stop and wait configuration. When all attempts fail, it re-raises the last exception.

---

### Step 2: Start the timer before the API call
- [x] At the start of the function body, capture the start time with `start_time = time.time()`

**Why here:** The duration must include all retry attempts and wait times, so the timer starts before any API call attempt.

**Technical detail:** `time.time()` returns seconds since epoch as a float. Subtracting start from end gives elapsed seconds.

---

### Step 3: Create the Gemini client
- [x] Create the client with `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`

**Why this structure:** The `genai.Client` constructor accepts an API key parameter. `os.getenv()` reads from the environment (which loads from `.env` via the existing `load_dotenv()` at the top of the file).

**Technical detail:** The client is created inside the function so if a retry happens, it creates a fresh client for each attempt.

---

### Step 4: Call the Gemini API
- [x] Create the config with `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API with `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`

**Why this structure:** The task rules specify this exact call structure. The `config` object wraps the system instruction, which tells Gemini its role (like "You are FinnacleDesk").

**Technical detail:** `client.models.generate_content()` is synchronous and returns a response object. If it fails (network error, rate limit, server error), it raises an exception, which triggers the retry decorator.

---

### Step 5: Extract the reply text
- [x] Get the reply with `reply_text = response.text if response.text else ""`

**Why the conditional:** Based on answer to Q1, an empty response is valid. `response.text` might be `None` or empty; we normalize it to an empty string.

**Technical detail:** Google's genai library provides `.text` as a convenience property that extracts text from the first candidate. If no text exists, it may return `None` or `""`.

---

### Step 6: Extract the token counts from usage_metadata
- [x] Read token counts from the response:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Build the usage dict: `usage_metadata = {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`

**Why these names:** The requirements specify using the exact field names from Gemini's response (`prompt_token_count`, `candidates_token_count`, `total_token_count`) and renaming them to match what the handler expects (`input_tokens`, `output_tokens`, `total_tokens`).

**Technical detail:** These are the real token counts that Google charges for. LangSmith reads this dict from the return value to calculate and display cost.

---

### Step 7: Calculate the duration
- [x] Calculate elapsed time with `duration = time.time() - start_time`

**Why here:** The timer stops after a successful response arrives. This captures total time including any retries and waits.

---

### Step 8: Return the result dictionary
- [x] Return `{"reply": reply_text, "usage_metadata": usage_metadata, "duration": duration}`

**Why this structure:** The handler expects a dict with exactly these three keys. Tests verify each key exists.

---

### Step 9: Handle retry exhaustion
- [x] Wrap the API call logic (steps 3-8) in a try-except block
- [x] In the except clause, catch any `Exception` that escapes all retries
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")` from the caught exception

**Why this structure:** When tenacity exhausts all retries, it re-raises the last exception. We catch it and convert it to `GeminiAPIError` with a short, user-friendly message. The handler turns this into "I apologize, but I'm having trouble connecting right now."

**Technical detail:** Using `raise GeminiAPIError(...) from e` preserves the original exception in the traceback for debugging while presenting a clean error type to the handler.

---

### Step 10: Verify the implementation
- [x] Check that the `@traceable` decorator line above the function is unchanged
- [x] Check that the retry decorator is correctly placed between `@traceable` and the function definition
- [x] Verify no logging statements were added (per Q6 answer: no logging during retries)
- [x] Verify the API key is never printed or logged

---

## Code Structure Summary

The final function will look approximately like this:

```python
@traceable(...)  # existing line, unchanged
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def call_gemini(message_text: str, system_instruction: str) -> dict:
    start_time = time.time()
    
    try:
        # Create client and call API
        # Extract reply and tokens
        # Calculate duration
        # Return result dict
        ...
    except Exception as e:
        raise GeminiAPIError("Gemini API unavailable after 3 attempts") from e
```

The function body is approximately 15-20 lines of straightforward code with no complex logic.

