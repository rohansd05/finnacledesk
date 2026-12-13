# Requirements Verification Questions - Module 3a

## Questions for Clarification

### 1. Which date field should determine "newest first" sorting?
The CSV has `expense_date` (when the expense happened) and `submitted_on` (when the claim was filed). Which field should control the sort order?

**Options:**
A. Sort by `submitted_on` (when the claim was submitted to the system)
B. Sort by `expense_date` (when the expense actually occurred)
C. Sort by `claim_id` (assuming higher IDs are newer)
D. Other (please describe)

**Recommended:** A (submitted_on), because that's when the employee would naturally think of as "when I filed it", and the test data shows EXP-0031 was submitted on 2026-12-02 while EXP-0027 was submitted on 2026-11-21, suggesting the test expects submitted_on order.

[Answer]: B

---

### 2. What error message should appear when there is no asker in the request?
The test checks that an error occurs and mentions "asker", but what exact message is clearest?

**Options:**
A. "Missing asker_id in request metadata"
B. "No asker identified for this request"
C. "get_my_expense_claims requires an asker_id"
D. Other (please describe)

**Recommended:** A, because it's precise about what's missing and where.

[Answer]: A

---

### 3. Should the tool log anything beyond the asker_id?
The existing `search_handbook` tool logs only the asker. Should `get_my_expense_claims` log the same way, or also log how many claims were returned?

**Options:**
A. Log only the asker_id (match the existing pattern exactly)
B. Log the asker_id and the count of claims returned
C. Log nothing (no logging at all)
D. Other (please describe)

**Recommended:** A, to keep the pattern consistent with `search_handbook`.

[Answer]: A

---

### 4. How should the tool handle an employee ID that exists in employees.csv but has no claims?
For example, if E013 (Sneha Patil) asks but has no claims in the CSV.

**Options:**
A. Return an empty list `[]`
B. Return an error message
C. Return `{"claims": [], "message": "No claims found"}`
D. Other (please describe)

**Recommended:** A (empty list), because that's what the test `test_an_unknown_employee_gets_no_claims` expects, and it's the simplest design.

[Answer]: A

---

### 5. Should the amount field be returned as a number or a string?
The CSV has amounts like `650` and `4200`. Should the JSON return these as integers, floats, or strings?

**Options:**
A. Integer (e.g., `"amount": 650`)
B. Float (e.g., `"amount": 650.0`)
C. String (e.g., `"amount": "650"`)
D. Other (please describe)

**Recommended:** A (integer), because the CSV shows whole numbers and the description says "rupees" which are typically whole units in systems like this.

[Answer]: A

---

### 6. Should the tool validate that the asker_id exists in employees.csv?
If someone calls the tool with asker_id "E999" (not in the employee list), should it check and fail, or just return an empty list?

**Options:**
A. Return an empty list (no validation needed)
B. Check employees.csv and return an error if the asker isn't a known employee
C. Check employees.csv and log a warning but still return an empty list
D. Other (please describe)

**Recommended:** A, because the test `test_an_unknown_employee_gets_no_claims` expects an empty list for E999, and the claims CSV is the source of truth for what claims exist.

[Answer]: A

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **Field names match the CSV exactly**: The JSON will use `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on` as field names.

2. **All CSV fields are included**: Every field from the CSV row appears in the JSON output, not just a subset.

3. **Date format is YYYY-MM-DD**: The CSV already uses this format, and the tool's description will specify it.

4. **Empty `decided_by` becomes empty string**: In the CSV, pending claims have no value in `decided_by`. This will be an empty string in the JSON.

5. **CSV reading is straightforward**: I'll use Python's standard `csv` module to read the file, since there's no requirement for a database or more complex data layer.

6. **The CSV path is relative to the project root**: The tool will read `data/expense_claims.csv` using a path relative to where the MCP server runs (which `mcp_runtime.py` shows is the project folder).

Please review the questions and fill in your answers, or just say "proceed with your recommendations" if they all look right.
