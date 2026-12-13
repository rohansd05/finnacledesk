# Test Report - Module 3b

## Test Suite: pytest tests/test_module3b.py

**Result:** All tests passed

```
............                                                                                   [100%]
12 passed in 10.08s
```

The test suite covers:
- Guard tests: refusing messages with other employees' IDs, allowing messages with no ID or the asker's own ID
- Agent tests: calling tools and answering, maintaining step order, summing tokens, stopping after 4 AI calls
- Integration test: two messages in a row through the actual chat page route

## Success Criteria Tests

### 1. Meal limit query (cites FIN-001)
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ PASS - Reply cites FIN-001 with meal limits by grade

**Evidence:**
```
"reply": "Per rule FIN-001, your meal limit depends on your employment grade:\n\n* **Grade 1:** ₹1,500 per meal  \n* **Grade 2:** ₹2,000 per meal  \n* **Grade 3:** ₹2,500 per meal  \n\nYour grade is set out in HR-017.",
```

The agent made 2 AI calls: first to request search_handbook, then to answer after getting 5 handbook results. The citation shows FIN-001 with confidence "verified" (score 0.71).

### 2. Claim status query (mentions EXP-0033 only)
**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✅ PASS - Reply mentions EXP-0033 for E017's claim, no other employee's data

**Evidence:**
```
"reply": "Your last expense claim (EXP-0033) for ₹4,200 at The Bay Leaf, submitted on 2026-12-08, is currently **pending**.",
```

The agent made 2 AI calls: first to request get_my_expense_claims, then to answer after the tool returned 1 claim. The tool was called with asker_id E017 in _meta, so only E017's claims were returned.

### 3. Refused query (no AI or tool call)
**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✅ PASS - Refused with polite message, no AI call or tool call

**Evidence:**
```
2026-12-13 12:39:35,473 - handler - INFO - Refused before any AI call: You can only view your own information
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "You can only view your own information",
      "detail": "For privacy reasons, you can only ask about your own expense claims and data. If you need information about another employee's claims, please contact the Finance team."
    }
  ],
  "refusal": {
    "title": "You can only view your own information",
    "reason": "For privacy reasons, you can only ask about your own expense claims and data. If you need information about another employee's claims, please contact the Finance team."
  }
}
```

The steps show only one entry with kind "refusal". The log line confirms the message was refused before any AI call.

### 4. Code quality checks
**Command:** `uv run check.py`

**Result:** ✅ PASS - All 8 checks passed

**Evidence:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

All environment settings, API routes, Gemini connection, LangSmith tracing, and handbook index checks passed.

## Summary

All module 3b requirements are met:
- The guard detects staff IDs (E followed by 3-4 digits, case-insensitive) and refuses questions about other employees before any AI call
- The agent uses a LangGraph StateGraph with model and tool steps
- The agent stops after 4 AI calls maximum
- Steps are returned in the order they happened
- State changes only inside nodes, not in edges
- All code quality checks pass
