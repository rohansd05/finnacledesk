# Test Report: Module 2 - RAG over the Handbook

## Test Execution Summary

All tests completed successfully. The three implemented functions (`split_into_rules`, `search`, `found_rule_ids`) work correctly and meet all requirements.

---

## Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:**
```
=============================== test session starts ================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\rohan\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                  collected 7 items                                                                   
tests\test_module2.py ......s                                                 [100%]
=========================== 6 passed, 1 skipped in 0.98s ===========================
```

**Analysis:** 6 tests passed, 1 skipped (the live test that requires RUN_LIVE=1). All unit tests for splitting, searching, and citation filtering work correctly.

---

## Index Building

**Command:** `uv run build_index.py`

**Result (final lines):**
```
2026-12-12 16:31:28,746 - __main__ - INFO - ============================================================
2026-12-12 16:31:28,746 - __main__ - INFO - ✓ Index building complete!
2026-12-12 16:31:28,746 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-12 16:31:28,746 - __main__ - INFO -   - Index: chroma_data/
2026-12-12 16:31:28,746 - __main__ - INFO -   - Rules indexed: 12
2026-12-12 16:31:28,746 - __main__ - INFO - ============================================================
```

**Analysis:** Successfully indexed all 12 handbook rules. The embeddings were generated and stored in ChromaDB.

---

## Integration Test: Meal Limit Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Reply:**
```
Your meal limit depends on your grade (FIN-001):

* Grade 1: ₹1,500
* Grade 2: ₹2,000
* Grade 3: ₹2,500

Your specific grade is set out in rule HR-017 (FIN-001).
```

**Citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
],
"confidence": {
  "level": "verified",
  "score": 0.71
}
```

**Analysis:** ✓ The reply correctly cites FIN-001, and the citations list contains only FIN-001 (a real rule the search found). Confidence level is "verified" with score 0.71.

---

## Integration Test: Made-up Rule (Hallucination Prevention)

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Reply:**
```
The handbook passages provided do not cover rule FIN-099. Please ask the Finance team.
```

**Citations:**
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

**Analysis:** ✓ No citations listed (the citations field is absent). FIN-099 (a made-up rule) does not appear as a source, even though it was mentioned in the question. The confidence level is correctly "unsure" with the note explaining why.

---

## Code Quality Checks

**Command:** `uv run check.py`

**Result:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks verified:**
- PASS: All .env settings have values
- PASS: GET / returns the chat page
- PASS: GET /api/employees returns staff list
- PASS: POST /api/chat returns reply, steps, usage
- PASS: Gemini answers test question
- PASS: LangSmith tracing is configured
- PASS: handle() returns a reply
- PASS: Handbook index exists

**Analysis:** All system checks pass, including the new handbook search integration.

---

## Summary

**All success criteria met:**

1. ✓ `uv run pytest tests/test_module2.py` passes: `6 passed, 1 skipped in 0.98s`
2. ✓ `uv run build_index.py` ends with: `Rules indexed: 12`
3. ✓ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, citations list contains only FIN-001
4. ✓ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. ✓ `uv run check.py` passes: `8/8 checks passed`

**Implementation complete.** The RAG system successfully splits the handbook, searches by semantic similarity, and filters out hallucinated rule IDs.
