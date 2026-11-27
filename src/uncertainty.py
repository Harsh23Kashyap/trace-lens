"""Descriptive task-cluster bootstrap; does not choose the frozen policy."""

import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    rows = [
        json.loads(line)
        for line in (ROOT / "results/examples.jsonl").read_text().splitlines()
    ]
    rows = [r for r in rows if r["split"] == "test"]
    families = sorted({r["family"] for r in rows})
    tasks = defaultdict(lambda: [[0, 0, 0, 0, 0, 0] for _ in families])
    for r in rows:
        v = tasks[r["base_id"]][families.index(r["family"])]
        if r["label"]:
            v[0] += 1
            v[2] += r["decisions"]["guard"] is True
            v[4] += r["decisions"]["selected"] is True
        else:
            v[1] += 1
            v[3] += r["decisions"]["guard"] is False
            v[5] += r["decisions"]["selected"] is False
    groups = list(tasks.values())
    rng = random.Random(2864)
    deltas = []
    invalid = 0
    for _ in range(2000):
        totals = [[0] * 6 for _ in families]
        for sampled in rng.choices(groups, k=len(groups)):
            for total, values in zip(totals, sampled):
                for k in range(6):
                    total[k] += values[k]
        if any(t[0] == 0 or t[1] == 0 for t in totals):
            invalid += 1
            continue
        base = sum(t[2] / t[0] * t[3] / t[1] for t in totals) / len(totals)
        hybrid = sum(t[4] / t[0] * t[5] / t[1] for t in totals) / len(totals)
        deltas.append(hybrid - base)
    deltas.sort()
    result = {
        "method": "Post hoc descriptive percentile bootstrap over held-out base-task clusters; all family variants/rollouts of a task resampled together",
        "seed": 2864,
        "requested_draws": 2000,
        "valid_draws": len(deltas),
        "draws_missing_family_denominator": invalid,
        "task_clusters": len(groups),
        "macro_gmean2_delta_95_percentile_interval": [
            deltas[int(0.025 * (len(deltas) - 1))],
            deltas[int(0.975 * (len(deltas) - 1))],
        ],
        "role": "Uncertainty context only; does not select threshold or alter the frozen primary success criterion. Finite tasks and suite-specific rules limit generalization.",
    }
    (ROOT / "results/uncertainty.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
