# Requirements: Module 2 - RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only real rules as sources—never made-up rule IDs.

## Functional Requirements

### FR1: Split handbook into searchable rules
**What:** Parse the Finance handbook markdown into individual rules, one passage per rule.

**Details:** 
- Match headings with the pattern `### **RULE-ID Title**` (e.g., `### **FIN-001 Meals**`)
- Extract `rule_id` (e.g., "FIN-001"), `title` (e.g., "Meals"), and `text` (the paragraph content below the heading, excluding the heading itself)
- Each rule's `text` runs from the end of its heading to the start of the next heading (or end of file), with leading/trailing whitespace stripped
- Combine as `full_content = f"{rule_id} {title}\n\n{text}"` for embedding
- Return 12 rules in handbook order

**Test:** `test_the_handbook_splits_into_its_12_rules()` expects exactly 12 rules with valid IDs; `test_each_rule_has_its_id_title_and_text()` checks FIN-001 has "2,500" in text but not "FIN-003".

---

### FR2: Search handbook by semantic similarity
**What:** Find the TOP_K (5) handbook passages most relevant to a question, ranked by similarity.

**Details:**
- Embed the question using `embed_question()` (Gemini embeddings with RETRIEVAL_QUERY task type)
- Query the ChromaDB collection using `open_collection()` with cosine distance
- Return up to 5 passages, best match first
- Each passage includes `rule_id`, `title`, `text`, `source` (from metadata), and `score` (0 to 1)
- Score = 1 - cosine_distance, clamped to [0, 1] range

**Test:** `test_the_closest_rule_comes_first()` expects the fake embedder to find FIN-003 first with score > 0.99; `test_passages_are_best_first_with_all_their_fields()` checks descending scores and all required fields.

---

### FR3: Filter citations to real rule IDs only
**What:** Extract rule IDs from Gemini's reply, keeping only IDs the search actually found.

**Details:**
- Scan the reply text for rule IDs matching the pattern `[A-Z]+-\d{3}` (case-sensitive)
- Keep only IDs that appear in the `passages` list from the search
- Return IDs in the order they first appear in the reply
- Each ID appears at most once in the result
- If the reply mentions "FIN-099" but the search didn't find it, exclude it

**Test:** `test_only_rule_ids_the_search_found_are_kept()` expects ["FIN-001"] when reply mentions "FIN-099 and FIN-001" but passages only contain FIN-001 and FIN-003; `test_a_made_up_rule_is_never_shown_as_a_source()` confirms FIN-099 never appears in citations.

---

## Guardrails

**G1: No hallucinated sources**
- **Risk:** Gemini might cite a made-up rule ID (e.g., FIN-099) that doesn't exist
- **Prevention:** `found_rule_ids()` acts as a filter, comparing the reply against the actual search results using plain Python string matching—no AI call that could hallucinate
- **Test:** The locked test verifies FIN-099 is excluded from citations even when Gemini mentions it

**G2: No data leakage between rules**
- **Risk:** A rule's text might accidentally include the next rule's content
- **Prevention:** `split_into_rules()` stops each rule's text at the next heading's position
- **Test:** Test checks FIN-001's text doesn't contain "FIN-003"

**G3: Consistent distance metric**
- **Risk:** Mismatch between embedding task types or distance metrics produces poor search results
- **Prevention:** Use RETRIEVAL_DOCUMENT for indexing (already done in given code), RETRIEVAL_QUERY for questions (given `embed_question()`), and cosine distance in both ChromaDB and score calculation
- **Test:** The fake embedder test expects cosine distance behavior (score > 0.99 for identical vectors)

---

## How Each Requirement is Tested

| Requirement | Test | Method |
|-------------|------|--------|
| FR1 | `test_the_handbook_splits_into_its_12_rules()` | Counts rules, checks IDs match pattern |
| FR1 | `test_each_rule_has_its_id_title_and_text()` | Verifies FIN-001 structure and boundaries |
| FR2 | `test_the_closest_rule_comes_first()` | Fake embedder returns vector closest to FIN-003 |
| FR2 | `test_passages_are_best_first_with_all_their_fields()` | Checks score ordering, range, and dict keys |
| FR3 | `test_only_rule_ids_the_search_found_are_kept()` | Direct call with known passages and reply |
| FR3 | `test_a_made_up_rule_is_never_shown_as_a_source()` | End-to-end handler test with mocked search |
| All | `test_live_the_meal_question_finds_fin_001()` | Live search with real index and API (manual only) |

Additional verification via success criteria: build index (12 rules), ask.py with real questions, and check.py for code quality.
