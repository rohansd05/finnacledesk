# Requirement Verification Questions: Module 6

## Assumptions

Based on the task description and existing code, I'm making these assumptions:

1. The recordings for RC-01.png and RC-10.png already exist in `evals/recordings/` and contain the correct Gemini responses for these cases.
2. The case IDs must be exactly `receipt-normal` and `receipt-hidden-instruction` as specified in the task.
3. Both cases follow the same YAML structure as existing receipt cases (`id`, `from`, `receipt`, `confirm`, `expect`).
4. The confirmation text "yes" is literal and matches what the existing cases use.
5. E012 and E013 are valid employee IDs already in the system.
6. The expected outcomes (approved with AUTO-001 for the normal receipt, manager_review for the hidden instruction) are what Gemini actually returned in the recordings.

## Questions

### Q1: Case ordering
Where exactly should the two new cases appear in the file?

A. At the very end, after the `manager-decides` case  
B. Before `manager-decides`, grouped with the other receipt cases  
C. Doesn't matter as long as they're at the end of the receipt cases section  
D. Other (please describe)

**Recommended: A** — The task says "at the end" and keeping them together makes the module's work clear.

[Answer]: A

### Q2: Expect field for receipt-normal
The task says expect "decision approved and rule AUTO-001". Should this include any other expect fields like `passed`?

A. Only `decision: approved` and `rule: AUTO-001`  
B. Add `passed: FIN-001` (or other rules) if the receipt passed specific checks  
C. Match whatever the recording actually contains  
D. Other (please describe)

**Recommended: A** — The task specifies exactly what to expect; keep it minimal unless the test requires more.

[Answer]: A

### Q3: Confirm field value
Should the `confirm` field be exactly "yes" or could it be "yes, file it" like some existing cases?

A. Exactly "yes" as written in the task  
B. "yes, file it" to match the user's actual response in the scenario  
C. Either works; the eval runner treats them the same  
D. Other (please describe)

**Recommended: A** — The task specifies "confirmed 'yes'" in quotes, suggesting the exact string.

[Answer]: A
