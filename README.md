# agent-evaluation-kit

Author: Jeffrey Appiagyei (@boakyejeff)

A small evaluation kit for an enterprise support agent, built for a follow-up
to Xcede in Dec 2026. Synthetic data only. This is an evaluation harness built
for this follow-up, never past employment work.

## Problem

Teams launching enterprise agents often compare two prompt or model versions
by reading a handful of transcripts and trusting the one that sounds better.
That misses three things a launch decision needs: whether tasks actually
complete, whether escalation to a human happens when it should, and whether
fluent answers contain unsupported claims.

## Approach

- 240 synthetic support tickets (seed 42) across billing, account access,
  technical, refund, and policy categories, each with known ground truth for
  difficulty and whether escalation is required (85 of 240 tickets require escalation).
- Two simulated agent versions answer every ticket. Version B is set up to
  complete more tasks and escalate more accurately, but to make unsupported
  claims more often, so the rubric has a real trade-off to catch.
- Every answer is scored against a written rubric: task completion weight 40,
  escalation correctness weight 35, groundedness weight 25.
- Every failure is tagged into a taxonomy: incomplete_task,
  missed_escalation, unnecessary_escalation, unsupported_claim.
- Drift between versions is reported overall and by ticket category, and
  both versions are checked against a stated go or no-go bar (completion at
  least 80% of tickets, escalation correctness at least 85% of tickets,
  unsupported claims at most 10% of tickets, mean rubric score at least 80).

The scoring core lives in rubric_engine.py, a shared engine reused across
three follow-up projects so each one scores the same way.

## How to run

    python3 run.py

Uses only the standard library and numpy. It writes results.json and
results.md next to the script and prints a summary. The run is seeded, so
the numbers below reproduce exactly.

## Results from the actual run

- Version B beats version A on the rubric, 82.8 against 77.0 of 100 across 240 synthetic tickets, driven by escalation correctness rising 10.8 points to 84.6% of 240 tickets.
- Version B still fails the stated go or no-go bar. Its unsupported claim rate rose to 12.5% of 240 tickets (30 tickets), above the 10% ceiling, and completion reached only 78.3% of 240 tickets against an 80% floor. Better on average is not ready to launch.
- The dominant failure class in version B is incomplete_task, 52 of 240 tickets, ahead of unsupported_claim at 30 of 240 tickets.
- Gains are uneven by category: billing improved +9.1 rubric points over 56 tickets, while policy_question moved only +0.2 points over 28 tickets. A pooled average would hide that.

| Measure | Version A | Version B | B minus A |
|---|---|---|---|
| Task completion rate, % of 240 tickets | 71.7 | 78.3 | +6.6 |
| Escalation correctness, % of 240 tickets | 73.8 | 84.6 | +10.8 |
| Unsupported claim rate, % of 240 tickets | 10.0 | 12.5 | +2.5 |
| Mean rubric score of 100 | 77.0 | 82.8 | +5.8 |

Both versions return NO-GO against the stated thresholds. Version A fails on
completion, escalation, and rubric score. Version B fails on completion,
escalation, and unsupported claims. The checklist is the deliverable a
deployment team could run before a client launch, with thresholds stated in
advance rather than negotiated after the numbers arrive.

## Limits

- The tickets and both agent versions are simulated. The point is the
  evaluation method, not a claim about any real product.
- Ground truth is known by construction here. On real tickets, escalation
  ground truth needs human labelling and agreement checks before scoring.
- The rubric weights and go or no-go thresholds are stated choices, open to
  challenge. A client with different risk tolerance should set them before
  the run, not after.
- One seed, 240 tickets. Category-level deltas on 28 to 59 tickets each are
  directional, not precise.

## Tie to my record

This build is tied to my real evaluation record, and it is labeled as built for this follow-up, not past employment. At Handshake AI (Oct 2025 to May 2026) I worked on evaluation rubrics, failure taxonomies, and model-drift memos. My llm-rag-evaluator project scored retrieval answers over 200 documents and 396 QA pairs, evaluation only. I am a PhD candidate in Data Science and Informatics at the University of Missouri, and a 2026 World Food Prize Foundation Top Agri-food Pioneer. Portfolio: https://boakyejeff.github.io
