# Code Generation Plan: Module 2 - RAG over the Handbook

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text boundaries: from end of current heading to start of next (or end of file)
- [x] Extract text substring, strip whitespace
- [x] Build full_content string: `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with keys: rule_id, title, text, full_content
- [x] Return list of rule dicts
- [x] Run test: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Run test: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get question vector
- [x] Call `open_collection()` to get ChromaDB collection
- [x] Query collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract from result: ids[0], distances[0], metadatas[0]
- [x] Build passages list: iterate through results
- [x] For each result, create passage dict with: rule_id, title, text, source (from metadata), score
- [x] Calculate score: `max(0.0, min(1.0, 1.0 - distance))`
- [x] Return passages list (already sorted by Chroma, best first)
- [x] Run test: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Run test: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply text
- [x] Build set of passage rule_ids: `{p["rule_id"] for p in passages}`
- [x] Initialize empty result list and seen set
- [x] Iterate through found IDs in order
- [x] For each ID: if in passage_ids and not in seen, add to result and mark as seen
- [x] Return result list
- [x] Run test: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Run test: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

## Step 4: Run full test suite
- [x] Run all module 2 tests: `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass (live test skipped)

## Step 5: Build the index
- [x] Run: `uv run build_index.py`
- [x] Verify output ends with: "Rules indexed: 12"

## Step 6: Test with ask.py
- [x] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify: reply mentions FIN-001 and citations list includes FIN-001
- [x] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify: no citation for FIN-099 (made-up rule)

## Step 7: Run code quality checks
- [x] Run: `uv run check.py`
- [x] Verify: all checks pass

## Step 8: Write test report
- [x] Document all test results with real output
- [x] Quote the pytest summary line
- [x] Quote the "Rules indexed" line from build_index.py
- [x] Quote relevant portions of ask.py outputs
- [x] Quote check.py results
