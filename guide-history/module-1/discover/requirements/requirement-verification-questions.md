# Requirements Verification Questions - Module 1

These questions clarify details needed to build `call_gemini()` correctly. Please fill in the `[Answer]:` line under each question.

---

## Question 1: Empty response handling
When Gemini returns a response but the text is empty (for example, the model returns no content), should `call_gemini()` treat this as:

**A)** A valid response - return `{"reply": "", "usage_metadata": {...}, "duration": ...}` with an empty string  
**B)** An error - retry the call as if it failed  
**C)** An error - raise `GeminiAPIError` immediately without retry  
**D)** Other (please describe)

**Recommended:** A - An empty reply is valid; the handler can decide what to tell the user.

**Why:** The tests expect a successful call to return a dict with "reply", even if empty. The handler already checks for empty messages from the user, so it can handle an empty AI response too.

[Answer]: A

---

## Question 2: What exceptions trigger a retry?
When a call to `genai.Client(...).models.generate_content()` raises an exception, which exceptions should trigger a retry?

**A)** Any exception at all (RuntimeError, ValueError, network errors, etc.)  
**B)** Only network-related exceptions (like connection errors, timeouts, 503 Service Unavailable)  
**C)** Only exceptions that inherit from a specific Gemini API error class  
**D)** Other (please describe)

**Recommended:** A - Retry any exception, since the tests use RuntimeError and don't specify a Gemini-specific error class.

**Why:** The locked test `test_a_failure_is_retried` raises `RuntimeError("503 The model is overloaded")`, so the retry decorator must catch at least RuntimeError. Retrying all exceptions is simpler and safer for a learning module.

[Answer]: A

---

## Question 3: Duration measurement across retries
When a call fails and retries, should `duration` measure:

**A)** Only the final successful attempt  
**B)** The total time from first attempt to final success, including wait time between retries  
**C)** The sum of attempt times, excluding wait time  
**D)** Other (please describe)

**Recommended:** B - Total elapsed time, including retries and waits.

**Why:** This gives the user the real wall-clock time their question took. It's what matters for user experience, and it's the simplest to measure (start timer before retry loop, stop after success).

[Answer]: B

---

## Question 4: Extracting the reply text
When reading the reply from the Gemini response object, should the code:

**A)** Use `response.text` directly  
**B)** Access `response.candidates[0].content.parts[0].text`  
**C)** Check if `response.text` exists; if not, use an empty string  
**D)** Other (please describe)

**Recommended:** A - Use `response.text` directly, the simplest accessor.

**Why:** Google's genai library provides `response.text` as a convenience property that handles extracting text from candidates. The fake test client returns `SimpleNamespace(text="Hello from Gemini.", usage_metadata=...)`, so `response.text` works directly.

[Answer]: A

---

## Question 5: GeminiAPIError message after 3 failures
When all 3 attempts fail, what message should `GeminiAPIError` contain?

**A)** A generic message like "Gemini API unavailable after 3 attempts"  
**B)** The original exception's message from the last attempt  
**C)** A detailed message listing all attempts and errors  
**D)** Other (please describe)

**Recommended:** A - A short, generic message.

**Why:** The task rules say "raise GeminiAPIError with a short message", and handler.py displays a friendly user message regardless of the error details. Keeping it simple avoids leaking technical details.

[Answer]: A

---

## Question 6: Logging during retries
Should `call_gemini()` log information about failed attempts and retries?

**A)** Yes, log each failed attempt at INFO level  
**B)** Yes, log each failed attempt at WARNING or ERROR level  
**C)** No, don't log anything; let the handler log the final result  
**D)** Other (please describe)

**Recommended:** B - Log at WARNING level when a retry happens.

**Why:** This helps with debugging without cluttering logs during normal operation. The logger is already set up in `gemini_client.py`. A warning on retry is useful context if all attempts fail.

[Answer]: C

---

## Assumptions

Based on the existing code and test file, I'm making these assumptions:

1. **API key validation:** The code assumes `GEMINI_API_KEY` exists in `.env` when `call_gemini()` runs. The function doesn't need to validate the key; `check.py` does that before anything runs.

2. **Response structure:** The Gemini response object will have `.text` and `.usage_metadata` attributes as shown in the test's FakeClient. This matches Google's genai library documentation.

3. **Model name:** `MODEL_NAME = "gemini-3.5-flash-lite"` is correct as given. I won't change it.

4. **Return type:** The function returns a plain dict (not a dataclass or Pydantic model) with keys "reply", "usage_metadata", and "duration", as the tests and handler expect.

5. **Thread safety:** Since this is a learning module running on a laptop, I assume `call_gemini()` doesn't need to be thread-safe or async.

6. **Tenacity configuration:** The retry waits will use `wait_exponential(multiplier=1, min=1, max=4)` as stated in the rules, which means: 1st retry waits 1 second, 2nd retry waits 2 seconds (exponential backoff capped at 4 seconds).

