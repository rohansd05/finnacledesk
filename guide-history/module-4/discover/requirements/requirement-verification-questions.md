# Requirements Verification Questions: Module 4

## Question 1: Duplicate check priority
When a claim is both a duplicate and past the deadline, which rule should be reported in `decided_by`?

**Options:**
- A) FIN-008 (duplicate) — it's checked last in the order
- B) FIN-003 (deadline) — it was violated first in the check order
- C) Either one is acceptable
- D) Other (please describe)

**Recommended:** A — the test `test_a_duplicate_wins_over_the_deadline` expects `decided_by` to be "FIN-008".

**Reason:** A duplicate indicates the same claim was already filed, which is the more specific problem to report.

[Answer]: D both should be reported

---

## Question 2: What happens when a grade has no limit in the rules?
If `claim["grade"]` is "4" (not in the rule card) or "" (empty), what should `decide_claim()` do?

**Options:**
- A) Approve it (no limit means unlimited)
- B) Send to manager_review — not clearly fine means a person decides
- C) Refuse it
- D) Other (please describe)

**Recommended:** B — the task rules say "anything not clearly fine goes to manager_review, never to approved: for example... a grade with no limit on the rule card."

**Reason:** When we don't know the limit, a person must look at it.

[Answer]: B 

---

## Question 3: Vendor normalization for duplicate checking
The docstring says vendors match "ignoring capitals and extra spaces". What normalization do you want?

**Options:**
- A) Lowercase and collapse multiple spaces to one, keeping leading/trailing spaces
- B) Lowercase and strip leading/trailing spaces, collapse internal spaces to one
- C) Lowercase and remove all spaces entirely
- D) Other (please describe)

**Recommended:** B — the test shows "Cafe  Aroma " (with two internal spaces and a trailing space) matching "CAFE AROMA".

**Reason:** This handles typos and varied formatting without breaking vendor names that contain spaces.

[Answer]: D "Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it."

---

## Question 4: Date comparison for the deadline
"30 days old passes, 31 fails" means what exactly when today is 2026-12-09?

**Options:**
- A) expense_date >= 2026-11-09 passes (today minus 30 days, inclusive)
- B) (today - expense_date).days <= 30 passes
- C) Same as A and B — they're equivalent
- D) Other (please describe)

**Recommended:** C — both are the same. The test shows expense_date "2026-11-09" passes and "2026-11-08" fails when today is "2026-12-09".

**Reason:** 2026-12-09 minus 2026-11-09 is 30 days (passes); 2026-12-09 minus 2026-11-08 is 31 days (fails).

[Answer]: D "Today (the course date) minus the expense date: 30 days passes, 31 fails and is refused under FIN-003."

---

## Question 5: Check ordering and early exit
Should `decide_claim()` check all three rules even if one fails, or stop at the first failure?

**Options:**
- A) Check all three and return all results, even if one fails
- B) Stop at the first failure (duplicate or deadline) and return only that
- C) Other (please describe)

**Recommended:** A — the test `test_a_claim_that_passes_all_three_rules_is_approved` expects all three checks in `result["checks"]`, and other tests like `test_a_duplicate_wins_over_the_deadline` imply all checks run.

**Reason:** Showing all three check results helps the employee and manager see the full picture.

[Answer]: A

---

## Question 6: What goes in each check's "checked" field?
The test `test_each_check_says_what_was_compared` expects `check["checked"]` to be a truthy value. What level of detail?

**Options:**
- A) A short description like "2600.0 against limit 2500.0 for grade 3"
- B) Just the values: "2600.0, 2500.0"
- C) A boolean (True if the check ran)
- D) Other (please describe)

**Recommended:** A — a human-readable sentence that shows what was compared.

**Reason:** This makes the check results easy to understand in logs and for debugging.

[Answer]: A

---

## Assumptions

1. **Date format:** The `expense_date` in the claim dict is a string in "YYYY-MM-DD" format. I'll parse it to a `datetime.date` object for comparison.

2. **Amount type:** The `amount` in the claim dict is already a number (int or float), not a string.

3. **Earlier claims format:** Each item in `earlier_claims` has at least `vendor` (string) and `expense_date` (string in "YYYY-MM-DD" format).

4. **Empty checks list:** If the function is called with valid inputs, it will always return three checks (one for each rule), regardless of pass/fail.

5. **Rules dict structure:** The `rules` dict will always have both `"meal_limit"` (a dict of grade -> amount) and `"max_age_days"` (an int).

6. **No validation needed:** I won't validate that claim fields exist or are the right type — the caller (`claim_decision.py`) ensures the inputs are correct.
