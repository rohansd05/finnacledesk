# Requirement Verification Questions: Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should we include the heading itself (e.g., "### **FIN-001 Meals**") in the `text` field, or only the paragraph content below it?

**Options:**
- A. Include the heading in `text`
- B. Only the paragraph content (recommended: the `full_content` field already combines ID, title and text)
- C. Other (please describe)

**Recommended:** B  
**Reason:** The test checks that FIN-001's text has "2,500" (the limits) but not "FIN-003" (the next rule), showing text is the paragraph only. The heading parts go into separate fields (rule_id, title) and are combined in full_content for embedding.

[Answer]: B

---

## Question 2: Whitespace in rule text
Should we strip leading/trailing whitespace from each rule's text, or preserve it exactly as it appears?

**Options:**
- A. Strip all leading and trailing whitespace (recommended)
- B. Preserve exactly as in the markdown
- C. Normalize but keep one newline at start/end
- D. Other (please describe)

**Recommended:** A  
**Reason:** The docstring says "with spaces trimmed", and clean text makes for better embeddings and display.

[Answer]:A

---

## Question 3: Score clamping
If the cosine distance from Chroma is somehow negative or greater than 1 (edge case), should we clamp the score to [0, 1]?

**Options:**
- A. Yes, clamp with max(0, min(1, score)) (recommended)
- B. No, trust Chroma's output
- C. Raise an error if out of range
- D. Other (please describe)

**Recommended:** A  
**Reason:** The requirement says "kept between 0 and 1", and clamping is defensive against floating-point quirks.

[Answer]:A

---

## Question 4: Rule ID extraction in reply
When scanning the reply for rule IDs, should we be case-sensitive (only "FIN-001") or case-insensitive (also "fin-001")?

**Options:**
- A. Case-sensitive only (recommended: the handbook uses capitals)
- B. Case-insensitive
- C. Other (please describe)

**Recommended:** A  
**Reason:** The handbook pattern is `[A-Z]+-\d{3}` (capitals only), and the desk should match what Gemini returns, which follows the passages we give it.

[Answer]:A

---

## Question 5: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also per FIN-001..."), should we include it once or preserve duplicates?

**Options:**
- A. Include each ID only once, in the order first mentioned (recommended)
- B. Preserve duplicates
- C. Other (please describe)

**Recommended:** A  
**Reason:** The docstring says "in the order the reply first names them", implying one appearance per ID. The citations list in handler.py also shows each rule once.

[Answer]:A

---

## Assumptions

1. **The handbook structure is stable**: All rules follow the pattern `### **RULE-ID Title**` with content below.
2. **Chroma distance metric is cosine**: The collection is created with `{"hnsw:space": "cosine"}` in build_index.py.
3. **TOP_K is sufficient**: Returning 5 passages gives enough context for Gemini to answer most questions.
4. **No partial rule IDs**: We only match complete IDs like "FIN-001", not partial strings like "FIN-" or "001".
5. **Empty search results are possible**: If the index is empty or corrupted, `search()` should return an empty list rather than crash.
6. **Rule order matters**: The handbook rules appear in a specific order, and we preserve that when splitting.
