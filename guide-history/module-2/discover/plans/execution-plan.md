# Execution Plan: Module 2 - RAG over the Handbook

## Files to Change

### 1. `build_index.py` - Add rule splitting logic
**Function:** `split_into_rules(text: str) -> list[dict]`

**What changes:**
- Replace the `NotImplementedError` with implementation
- Use the given `RULE_ID_PATTERN` to find all headings: `re.finditer(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*', text)`
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from end of heading to start of next heading (or end of file)
- Strip whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why:** The handbook markdown needs to be split into individual passages for embedding. Each passage represents one rule.

---

### 2. `handbook_search.py` - Add search function
**Function:** `search(question: str) -> List[dict]`

**What changes:**
- Replace the `NotImplementedError` with implementation
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results: ids, distances, metadatas
- Build passage dicts with rule_id, title, text, source from metadata
- Calculate score as `max(0, min(1, 1 - distance))` for each passage
- Return list sorted by score descending (Chroma already returns them best-first)

**Why:** We need to find the most relevant handbook rules for a given question using vector similarity.

---

### 3. `handbook_search.py` - Add citation filtering
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**What changes:**
- Replace the `NotImplementedError` with implementation
- Use the given `RULE_ID` pattern to find all matches in reply: `RULE_ID.findall(reply)`
- Build a set of passage rule_ids for fast lookup
- Iterate through found IDs in order, keeping only those in the passage set
- Use a set or dict to track already-seen IDs (keep first occurrence only)
- Return list of unique IDs in order of first mention

**Why:** Gemini might hallucinate rule IDs. We filter to show only real rules the search found.

---

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module2.py` covers all requirements:
- `test_the_handbook_splits_into_its_12_rules()` - validates rule splitting
- `test_each_rule_has_its_id_title_and_text()` - checks rule structure
- `test_the_closest_rule_comes_first()` - verifies search ranking
- `test_passages_are_best_first_with_all_their_fields()` - checks search output format
- `test_only_rule_ids_the_search_found_are_kept()` - validates citation filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - end-to-end hallucination prevention
- `test_live_the_meal_question_finds_fin_001()` - live test (requires API key, runs only with RUN_LIVE=1)

---

## What We Will NOT Do

**No changes to:**
- `handler.py` - already calls our search functions correctly
- `build_index.py` download/embedding logic - given and working
- `handbook_search.py` helper functions (`open_collection`, `embed_question`) - given
- `tests/test_module2.py` - locked test file
- Any UI files or main.py - not in scope
- ChromaDB version or settings - pinned at 1.5.9 with cosine distance

**No new features:**
- No query expansion or reranking (keep it simple: embed and search)
- No caching of search results (each question is searched fresh)
- No pagination of results (TOP_K = 5 is sufficient)
- No fuzzy matching of rule IDs (exact pattern match only)

---

## Implementation Order

1. **First:** `split_into_rules()` in `build_index.py`
   - Run test: `pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
   - Verify: returns 12 rules with correct structure

2. **Second:** `search()` in `handbook_search.py`
   - Run test: `pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
   - Verify: returns passages with scores, best-first ordering

3. **Third:** `found_rule_ids()` in `handbook_search.py`
   - Run test: `pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
   - Verify: filters out hallucinated IDs

4. **Finally:** Run full test suite and success criteria
   - `uv run pytest tests/test_module2.py` (all tests pass)
   - `uv run build_index.py` (outputs "Rules indexed: 12")
   - `uv run ask.py "What is my meal limit?" --as E012` (cites FIN-001)
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` (no citation for FIN-099)
   - `uv run check.py` (all checks pass)

---

## Summary

This is a **focused implementation**: three functions, no new files, all tested by the given test suite. The work flows in order: split the handbook, search it, filter the citations. Each step has clear tests to verify it works before moving to the next.
