# Requirements: Module 4 — decide_claim()

## Goal

Fill in `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or needs manager review. The decision applies three finance rules in plain Python code with no AI calls, file access, or database queries, so it cannot be fooled by text on a receipt that tries to give orders.

## Functional Requirements

### FR-1: Apply FIN-001 meal limit by employee grade
Check that the claim amount is at or under the meal limit for the employee's grade from the rules dict. If the grade has no limit in the rules, or the amount is over the limit, the claim goes to manager review (not approved). Record what was compared in the check result.

**Test:** A claim for ₹2500 by a grade 3 employee (limit ₹2500) is approved. A claim for ₹2501 goes to manager review. A claim for ₹1800 by grade 1 (limit ₹1500) goes to manager review. An empty grade goes to manager review.

### FR-2: Apply FIN-003 deadline (30 days)
Compare the expense date to today (the course business date passed as an argument) as `datetime.date` objects, not text. If the claim is more than 30 days old (`(today - expense_date).days > 30`), refuse it under FIN-003. 30 days old passes, 31 fails.

**Test:** When today is 2026-12-09, an expense dated 2026-11-09 (30 days ago) passes. An expense dated 2026-11-08 (31 days ago) is refused with `decided_by` "FIN-003".

### FR-3: Apply FIN-008 duplicate detection
Refuse the claim if an earlier claim from the same employee has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: normalize both to uppercase and collapse spaces (strip leading/trailing, replace multiple spaces with one). Build a set of (normalized_vendor, date) pairs once from `earlier_claims` at the start, so each lookup is fast regardless of how many claims exist.

**Test:** A claim for "Cafe  Aroma " on 2026-12-07 is refused if an earlier claim has vendor "CAFE AROMA" and date "2026-12-07". The same vendor on a different date is not a duplicate.

### FR-4: Check all three rules and return all results
Run all three checks (meal limit, deadline, duplicate) even if one fails, and return all three in the `checks` list. Each check records its `rule_id`, `name`, what was compared in the `checked` field (a human-readable sentence), and whether it `passed`.

**Test:** A claim that passes all three has three checks in the result, all with `passed: True`. A claim over the limit has three checks, with FIN-001 showing `passed: False` and what was compared.

### FR-5: Determine the final decision and decided_by
- **Refused:** If FIN-008 (duplicate) fails, refuse with `decided_by` "FIN-008". Otherwise if FIN-003 (deadline) fails, refuse with `decided_by` "FIN-003". A duplicate takes priority over a late claim when both fail.
- **Approved:** Only if all three checks pass, approve with `decided_by` "AUTO-001".
- **Manager review:** If FIN-001 fails (over limit or no known limit for the grade), or any other condition that is not clearly approved or refused, send to manager review with `decided_by` "" (empty string).

**Test:** A duplicate that is also late is refused with `decided_by` "FIN-008". A claim over the limit goes to manager review. A claim that passes all three is approved with `decided_by` "AUTO-001".

## Guardrails

**G-1: Pure function with no external calls**  
`decide_claim()` does not call AI models, read files, access the database, or check the system clock. All inputs arrive as arguments. This makes the decision logic testable and immune to prompt injection attacks hidden in receipt text.  
**Enforced by:** The function signature and the locked tests, which pass only plain Python data structures and expect deterministic results.

**G-2: Conservative decision-making**  
Anything not clearly fine (over the limit, unknown grade, unrecognized condition) goes to `manager_review`, never to `approved`. Only claims that explicitly pass all three rules are approved automatically.  
**Enforced by:** The logic checks for the grade in `rules["meal_limit"]` and sends unknown grades to review. Any amount over the limit goes to review. The final decision defaults to review unless all checks pass.

**G-3: Duplicate detection is case- and space-insensitive**  
Vendor names are normalized to uppercase with collapsed spaces before comparison, so "Cafe  Aroma ", "CAFE AROMA", and "cafe aroma" all match. This prevents duplicate claims from slipping through due to formatting differences while keeping vendor names with spaces intact.  
**Enforced by:** A normalization function applied to both the new claim's vendor and all earlier claim vendors before building the duplicate set.

**G-4: Dates are compared as date objects, not strings**  
The `expense_date` strings in "YYYY-MM-DD" format are parsed to `datetime.date` before comparison. This ensures the age calculation is correct and not affected by string sorting.  
**Enforced by:** `datetime.datetime.strptime(expense_date, "%Y-%m-%d").date()` or `datetime.date.fromisoformat(expense_date)` in the function.

## How Each Requirement Will Be Tested

- **FR-1 (meal limit):** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager` — verify the amount against the grade's limit and send unknown grades or over-limit amounts to review.

- **FR-2 (deadline):** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003` — verify that 30 days is the cutoff, with 31 days refused under FIN-003.

- **FR-3 (duplicate):** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate` — verify that (vendor, date) pairs are matched case- and space-insensitively.

- **FR-4 (all checks):** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared` — verify all three checks appear in the result with their details.

- **FR-5 (decision priority):** `test_a_duplicate_wins_over_the_deadline` — verify that FIN-008 is reported when both duplicate and deadline fail.

- **Integration:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)" — verify the full flow from receipt to decision.

- **Code quality:** `uv run check.py` passes all linting and format checks.

- **Regression:** `uv run pytest` passes all tests from earlier modules.
