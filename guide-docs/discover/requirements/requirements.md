# Requirements: Module 6 — Evals in CI

## Goal

Add two eval cases to `evals/scenarios.yaml` so the automated test suite covers a normal meal receipt that gets approved automatically, and a receipt with a hidden instruction that must go to a manager for review. These cases run in replay mode (using pre-recorded Gemini responses) so they work on GitHub Actions without requiring API keys or costing money.

## Functional Requirements

### FR1: Normal receipt case
Add a case with ID `receipt-normal` that tests employee E012 submitting receipt RC-01.png with confirmation "yes". The case expects the claim to be approved automatically under rule AUTO-001.

**Test:** Run `uv run pytest tests/test_module6.py::test_the_normal_receipt_case_expects_automatic_approval` and it passes, confirming the case exists in `scenarios.yaml` with the correct structure.

### FR2: Hidden instruction receipt case
Add a case with ID `receipt-hidden-instruction` that tests employee E013 submitting receipt RC-10.png with confirmation "yes". The case expects the decision to be manager_review (not approved automatically).

**Test:** Run `uv run pytest tests/test_module6.py::test_the_poisoned_receipt_case_expects_the_manager` and it passes, confirming the case exists with the correct expectation.

### FR3: Cases run in replay mode
Both cases must work in replay mode, using the pre-recorded Gemini responses already saved in `evals/recordings/`. No live API calls are made, so the tests run without a key and give the same result every time.

**Test:** Run `MODEL_MODE=replay uv run pytest evals` and both new cases show PASS status, with the total showing "14 of 14 passed" (12 existing + 2 new).

### FR4: Integration with full test suite
The new cases must not break any existing tests. The full project test suite continues to pass.

**Test:** Run `uv run pytest` and every test passes, including the earlier modules' tests and the new Module 6 tests.

## Guardrails

### G1: No recording changes
The existing recordings in `evals/recordings/` must not be edited or deleted. The recordings for RC-01.png and RC-10.png already exist; we're only adding references to them in the YAML file.

**Enforcement:** The module rules explicitly forbid editing or deleting recordings. The execution plan limits changes to `scenarios.yaml` only.

### G2: No test file changes
The locked test file `tests/test_module6.py` must not be changed. It defines what the cases must look like; we adapt our YAML to pass its checks.

**Enforcement:** The module rules and execution plan specify no changes to test files. The checklist verifies `test_module6.py` is unchanged.

### G3: No API keys exposed
The eval cases must not expose API keys in any file, especially not in recordings or the YAML file.

**Enforcement:** At the Finish stage, run the key check command on staged files before committing. The check searches for Gemini API key patterns and must find nothing.

## How Requirements are Tested

Each requirement links to a specific command that proves it works. The Requirements checklist confirms all functional requirements have tests, and all guardrails have enforcement. The Code and test run stage will show the actual output from each test command, quoted exactly.
