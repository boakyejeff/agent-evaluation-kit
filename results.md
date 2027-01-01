# eval-kit results

Synthetic data only, seed 42, 240 tickets. Built for this follow-up.

| Measure | Version A | Version B | B minus A |
|---|---|---|---|
| Task completion rate (%) | 71.7 | 78.3 | +6.6 |
| Escalation correctness (%) | 73.8 | 84.6 | +10.8 |
| Unsupported claim rate (%) | 10.0 | 12.5 | +2.5 |
| Mean rubric score (0 to 100) | 77.0 | 82.8 | +5.8 |

## Failure taxonomy counts

| Failure class | Version A | Version B |
|---|---|---|
| incomplete_task | 68 | 52 |
| missed_escalation | 24 | 15 |
| unnecessary_escalation | 39 | 22 |
| unsupported_claim | 24 | 30 |

## Go or no-go checklist (thresholds stated in run.py)

- version_a: NO-GO (failed: task_completion, escalation_correctness, mean_rubric_score)
- version_b: NO-GO (failed: task_completion, escalation_correctness, unsupported_claims)

## Rubric score by ticket category

| Category | Tickets | Version A | Version B | Delta |
|---|---|---|---|---|
| billing | 56 | 77.1 | 86.2 | +9.1 |
| account_access | 59 | 77.7 | 85.8 | +8.1 |
| technical | 55 | 75.9 | 82.3 | +6.4 |
| refund | 42 | 76.4 | 78.0 | +1.6 |
| policy_question | 28 | 78.0 | 78.2 | +0.2 |
