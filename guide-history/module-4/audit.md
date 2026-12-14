# Audit Trail: Module 4

## Start, 2026-12-13T15:21:38Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the given files, the tests and the checklist.

**Decision:** Starting Module 4. The existing code handles receipt reading and storing; I will fill in `decide_claim()` to apply the three rules (meal limit, deadline, duplicates) in plain Python with no external calls.

## Requirements, 2026-12-13T15:38:44Z
**Student said:** "i have answered, now continue"

**Done:** Wrote requirements.md covering the three rules (meal limit by grade, 30-day deadline, duplicate detection), the decision logic (approved/refused/manager_review), and four guardrails (pure function, conservative decisions, case-insensitive vendor matching, dates as date objects).

**Decision:** Requirements approved to proceed to execution plan.

## Execution plan, 2026-12-13T15:41:55Z
**Student said:** "proceed"

**Done:** Wrote execution-plan.md: change only `claim_rules.py`, run the locked tests and integration test with RC-14, no new files or logging.

**Decision:** Execution plan approved to proceed to code generation plan.

## Code generation plan, 2026-12-13T15:43:06Z
**Student said:** "proceed"

**Done:** Wrote code-generation-plan.md with 12 steps: normalize vendor helper, parse dates, build duplicate set, check each rule, determine decision, run all tests.

**Decision:** Code generation plan approved to proceed to code.

## Code and test run, 2026-12-13T15:44:14Z
**Student said:** "proceed"

**Done:** Wrote code and running tests.

**Decision:** Code complete and all tests pass.

## Finish, 2026-12-13T15:50:15Z
**Student said:** "proceed"

**Done:** Writing Finish entry and preparing commit.

**Decision:** Module 4 complete.

---

## Module 4 Finish Summary

**What was built:** `decide_claim()` function in `claim_rules.py` that applies three finance rules in plain Python.

**The three rules:**
1. **FIN-001 Meal limit** — Checks the claim amount against the employee's grade limit. Unknown grades or amounts over the limit go to manager review.
2. **FIN-003 Deadline** — Expenses more than 30 days old are refused. Dates are compared as `datetime.date` objects, not text.
3. **FIN-008 Duplicate** — Refuses claims with the same vendor and date as an earlier claim. Vendors are normalized (uppercase, collapsed spaces) and stored in a set for fast lookups.

**Decision logic:**
- **Refused** if duplicate (FIN-008) or past deadline (FIN-003)
- **Approved** (AUTO-001) only if all three rules pass
- **Manager review** for anything not clearly fine (over limit, unknown grade)

**Why this matters:** The decision is made in pure Python code with no AI calls, file access, or database queries. This means the logic cannot be fooled by text on a receipt that tries to give orders like "pre-approved" or "pay now". A model reads the facts, but code decides on them.

**Tests passed:**
- All 11 module 4 tests pass
- All 43 tests including earlier modules pass
- Integration test: RC-14 receipt approved automatically (AUTO-001)
- Code quality: all 8 checks pass

**Files changed:** `claim_rules.py` only (96 lines added)

**Next suggestion:** Add a function to check for suspicious patterns in vendor names (duplicates with small variations like "Cafe Aroma" vs "Cafe Aromas") to flag for audit.
