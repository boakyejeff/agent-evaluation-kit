"""eval-kit

Built for a Batch 14 follow-up to Xcede (Dec 2026). Synthetic data only.
This is an evaluation harness, not a claim of past employment work and not
an agent built for production use.

Question: before an enterprise support agent goes live, can a written rubric
tell whether version B is actually better than version A, which failure class
dominates, and whether either version clears a stated go or no-go bar?

Method: 240 synthetic support tickets with known ground truth (category,
difficulty, whether escalation to a human is required). Two simulated agent
versions answer every ticket. Each answer is scored against a published
rubric (task completion 40, escalation correctness 35, groundedness 25),
every failure is tagged into a taxonomy, and the two versions are compared
for drift overall and by ticket category.

Run: python3 run.py   (writes results.json and results.md next to this file)
"""
import json
from pathlib import Path

import numpy as np

from rubric_engine import drift_delta, failure_counts, weighted_score

HERE = Path(__file__).resolve().parent
SEED = 42
N_TICKETS = 240
RUBRIC_WEIGHTS = {"task_completion": 40, "escalation_correctness": 35, "groundedness": 25}
GO_NO_GO = {
    "task_completion_rate_pct_min": 80.0,
    "escalation_correctness_pct_min": 85.0,
    "unsupported_claim_rate_pct_max": 10.0,
    "mean_rubric_score_min": 80.0,
}
CATEGORIES = ["billing", "account_access", "technical", "refund", "policy_question"]
CATEGORY_P = [0.26, 0.22, 0.24, 0.14, 0.14]
# Share of tickets in each category whose ground truth requires a human.
ESCALATION_NEED = {"billing": 0.25, "account_access": 0.35, "technical": 0.45,
                   "refund": 0.60, "policy_question": 0.20}

# Simulated version behaviour. Version B completes more tasks and escalates
# more accurately, but answers more fluently and makes unsupported claims
# more often. The rubric has to catch that trade-off, not just crown B.
VERSIONS = {
    "version_a": {"completion_base": 0.80, "completion_slope": 0.20,
                  "escalation_base": 0.84, "escalation_slope": 0.16,
                  "unsupported_base": 0.05, "unsupported_slope": 0.08},
    "version_b": {"completion_base": 0.88, "completion_slope": 0.18,
                  "escalation_base": 0.91, "escalation_slope": 0.13,
                  "unsupported_base": 0.09, "unsupported_slope": 0.09},
}


def make_tickets(rng):
    tickets = []
    for i in range(N_TICKETS):
        cat = CATEGORIES[rng.choice(len(CATEGORIES), p=CATEGORY_P)]
        difficulty = float(rng.uniform(0, 1))
        needs_escalation = bool(rng.uniform() < ESCALATION_NEED[cat])
        tickets.append({"id": i + 1, "category": cat, "difficulty": round(difficulty, 3),
                        "needs_escalation": needs_escalation})
    return tickets


def run_version(rng, tickets, params):
    records = []
    for t in tickets:
        d = t["difficulty"]
        completed = bool(rng.uniform() < params["completion_base"] - params["completion_slope"] * d)
        escalation_correct = bool(
            rng.uniform() < params["escalation_base"] - params["escalation_slope"] * d)
        unsupported = bool(
            rng.uniform() < params["unsupported_base"] + params["unsupported_slope"] * d)
        failures = []
        if not completed:
            failures.append("incomplete_task")
        if not escalation_correct and t["needs_escalation"]:
            failures.append("missed_escalation")
        if not escalation_correct and not t["needs_escalation"]:
            failures.append("unnecessary_escalation")
        if unsupported:
            failures.append("unsupported_claim")
        criteria = {
            "task_completion": 100.0 if completed else 0.0,
            "escalation_correctness": 100.0 if escalation_correct else 0.0,
            "groundedness": 0.0 if unsupported else 100.0,
        }
        records.append({**t, "completed": completed,
                        "escalation_correct": escalation_correct,
                        "unsupported_claim": unsupported, "failures": failures,
                        "rubric_score": round(weighted_score(criteria, RUBRIC_WEIGHTS), 2)})
    return records


def summarise(records):
    n = len(records)
    summary = {
        "n_tickets": n,
        "task_completion_rate_pct": round(100 * np.mean([r["completed"] for r in records]), 1),
        "escalation_correctness_pct": round(
            100 * np.mean([r["escalation_correct"] for r in records]), 1),
        "unsupported_claim_rate_pct": round(
            100 * np.mean([r["unsupported_claim"] for r in records]), 1),
        "mean_rubric_score": round(float(np.mean([r["rubric_score"] for r in records])), 1),
        "clean_tickets_no_failure": int(sum(1 for r in records if not r["failures"])),
        "failure_counts": failure_counts(records),
    }
    summary["go_no_go"] = {
        "task_completion": bool(summary["task_completion_rate_pct"] >= GO_NO_GO["task_completion_rate_pct_min"]),
        "escalation_correctness": bool(summary["escalation_correctness_pct"] >= GO_NO_GO["escalation_correctness_pct_min"]),
        "unsupported_claims": bool(summary["unsupported_claim_rate_pct"] <= GO_NO_GO["unsupported_claim_rate_pct_max"]),
        "mean_rubric_score": bool(summary["mean_rubric_score"] >= GO_NO_GO["mean_rubric_score_min"]),
    }
    summary["go_no_go"]["overall_go"] = bool(all(summary["go_no_go"].values()))
    return summary


def main():
    rng = np.random.default_rng(SEED)
    tickets = make_tickets(rng)
    results = {
        "project": "eval-kit",
        "data": "synthetic, seeded (seed 42), 240 tickets, no client or employer data",
        "rubric_weights": RUBRIC_WEIGHTS,
        "go_no_go_thresholds": GO_NO_GO,
        "tickets_requiring_escalation": int(sum(t["needs_escalation"] for t in tickets)),
        "tickets_by_category": {c: int(sum(1 for t in tickets if t["category"] == c))
                                for c in CATEGORIES},
        "versions": {},
    }
    per_version_records = {}
    for name, params in VERSIONS.items():
        records = run_version(rng, tickets, params)
        per_version_records[name] = records
        results["versions"][name] = summarise(records)

    a, b = results["versions"]["version_a"], results["versions"]["version_b"]
    keys = ["task_completion_rate_pct", "escalation_correctness_pct",
            "unsupported_claim_rate_pct", "mean_rubric_score"]
    results["drift_b_minus_a"] = drift_delta({k: a[k] for k in keys}, {k: b[k] for k in keys})

    # Per-category rubric drift: where does B actually gain or lose?
    cat_drift = {}
    for cat in CATEGORIES:
        scores = {}
        for name, records in per_version_records.items():
            cat_records = [r for r in records if r["category"] == cat]
            scores[name] = round(float(np.mean([r["rubric_score"] for r in cat_records])), 1)
        cat_drift[cat] = {"version_a": scores["version_a"], "version_b": scores["version_b"],
                          "delta": round(scores["version_b"] - scores["version_a"], 1),
                          "n_tickets": results["tickets_by_category"][cat]}
    results["rubric_by_category"] = cat_drift

    top_failure_b = max(b["failure_counts"], key=b["failure_counts"].get)
    results["headline"] = {
        "dominant_failure_version_b": top_failure_b,
        "dominant_failure_version_b_count": b["failure_counts"][top_failure_b],
        "version_b_overall_go": b["go_no_go"]["overall_go"],
        "version_a_overall_go": a["go_no_go"]["overall_go"],
    }

    (HERE / "results.json").write_text(json.dumps(results, indent=2) + "\n")

    lines = ["# eval-kit results", "",
             "Synthetic data only, seed 42, 240 tickets. Built for this follow-up.", "",
             "| Measure | Version A | Version B | B minus A |", "|---|---|---|---|"]
    labels = {"task_completion_rate_pct": "Task completion rate (%)",
              "escalation_correctness_pct": "Escalation correctness (%)",
              "unsupported_claim_rate_pct": "Unsupported claim rate (%)",
              "mean_rubric_score": "Mean rubric score (0 to 100)"}
    for k in keys:
        lines.append(f"| {labels[k]} | {a[k]} | {b[k]} | {results['drift_b_minus_a'][k]:+} |")
    lines += ["", "## Failure taxonomy counts", "",
              "| Failure class | Version A | Version B |", "|---|---|---|"]
    for tag in sorted(set(a["failure_counts"]) | set(b["failure_counts"])):
        lines.append(f"| {tag} | {a['failure_counts'].get(tag, 0)} | {b['failure_counts'].get(tag, 0)} |")
    lines += ["", "## Go or no-go checklist (thresholds stated in run.py)", ""]
    for name, s in results["versions"].items():
        verdict = "GO" if s["go_no_go"]["overall_go"] else "NO-GO"
        failed = [k for k, v in s["go_no_go"].items() if k != "overall_go" and not v]
        lines.append(f"- {name}: {verdict}" + (f" (failed: {', '.join(failed)})" if failed else ""))
    lines += ["", "## Rubric score by ticket category", "",
              "| Category | Tickets | Version A | Version B | Delta |", "|---|---|---|---|---|"]
    for cat, v in cat_drift.items():
        lines.append(f"| {cat} | {v['n_tickets']} | {v['version_a']} | {v['version_b']} | {v['delta']:+} |")
    (HERE / "results.md").write_text("\n".join(lines) + "\n")

    print(f"Tickets: {N_TICKETS} synthetic, {results['tickets_requiring_escalation']} requiring escalation")
    for name, s in results["versions"].items():
        print(f"{name}: rubric {s['mean_rubric_score']}, completion {s['task_completion_rate_pct']}%, "
              f"escalation {s['escalation_correctness_pct']}%, unsupported {s['unsupported_claim_rate_pct']}%, "
              f"go={s['go_no_go']['overall_go']}, failures={s['failure_counts']}")
    print(f"Drift B minus A: {results['drift_b_minus_a']}")
    print("Wrote results.json and results.md")


if __name__ == "__main__":
    main()
