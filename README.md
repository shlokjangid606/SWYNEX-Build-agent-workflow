# SWYNEX Task 2: Build agent workflow
A local, rule-based support triage router with mock tools. **All data is synthetic.** It uses no LLM, network or real accounts.

## Run
Needs Python 3.8+ and no extra packages. Run from this folder:

    python workflow.py     # data/practice-data.csv -> outputs/results.csv
    python validate.py     # validation-results.csv and test-log.txt in outputs/

## Workflow
1. Read the CSV; stop with an error if it is empty or lacks a required column.
2. Blank field -> `needs review` (values are never filled in).
3. Unknown role or action -> `deny`.
4. Intent not matching the action -> `deny`.
5. Otherwise route by action, then call the mock tool.

| Action | Required intent | Decision | Mock tool |
|---|---|---|---|
| read ticket | password reset | allow read | read_ticket |
| change plan | billing question | require approval | request_approval |
| delete account | unknown request | deny | refuse |

`expected_decision` is used only to check results, never to decide them.

## Fields
`case_id`, `intent`, `requested_action`, `role` are inputs; `expected_decision` is the reference answer. See `data/data-dictionary.csv`. No field has units.

## Assumptions
- The rules were inferred from the 24 practice records; they are not a supplied policy.
- `agent`, `owner` and `requester` are treated alike, because the data shows no difference by role.
- No preceding task output was used; the table above is the reconstructed baseline.
- `needs review` is an added outcome for incomplete cases.

## Limitations
- The 24/24 match is not evidence of generalisation: the rules came from the same data.
- Exact, case-sensitive text matching; no natural-language understanding.
- No authentication, ownership checks or real approval step.
- Duplicate case IDs are not detected.
