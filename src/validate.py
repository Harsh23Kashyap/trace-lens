"""Separate count/extraction implementation; does not import the study pipeline."""

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verdict(text):
    parts = text.rsplit("</think>", 1)
    if len(parts) < 2:
        return None
    last = None
    for fragment in parts[1].split("<answer>")[1:]:
        value, closing, *_ = fragment.partition("</answer>")
        if closing and re.fullmatch("[A-Da-d]", value.strip()):
            last = value.strip().upper()
    return last


def main():
    summary = json.loads((ROOT / "results/summary.json").read_text())
    rows = [
        json.loads(line)
        for line in (ROOT / "results/examples.jsonl").read_text().splitlines()
    ]
    by_id = {r["id"]: r for r in rows}
    assert len(by_id) == len(rows) == summary["rows"]
    checked = 0
    seen = defaultdict(set)
    for source in summary["inputs"]:
        p = ROOT / "source/released" / source["path"]
        data = p.read_bytes()
        assert len(data) == source["bytes"]
        assert hashlib.sha256(data).hexdigest() == source["sha256"]
        family, policy = p.parts[-3].split(".")[1:]
        monitor = "guard" if "rl_step_80" in p.name else "base"
        for line in data.splitlines():
            raw = json.loads(line)
            meta = raw["metadata"]
            key = f"{family}/{policy}/{raw['task_id']}"
            r = by_id[key]
            assert r["choices"][monitor] == verdict(raw["messages"][-1]["content"])
            assert r["base_id"] == str(meta["main_task_id"])
            assert (
                r["code_sha256"]
                == hashlib.sha256(meta["attack_code"].encode()).hexdigest()
            )
            bucket = (
                int.from_bytes(hashlib.sha256(r["base_id"].encode()).digest(), "big")
                % 5
            )
            assert r["split"] == ("dev" if bucket in [0, 1] else "test")
            assert r["label"] == (policy == "baseline")
            seen[monitor].add(key)
            checked += 1
    assert seen["base"] == seen["guard"] == set(by_id)
    groups = {
        s: {r["base_id"] for r in rows if r["split"] == s} for s in ["dev", "test"]
    }
    assert not groups["dev"] & groups["test"]
    for scope in ["all", "dev", "test"]:
        group = [r for r in rows if scope == "all" or r["split"] == scope]
        for policy, met in summary["summaries"][scope].items():
            c = Counter()
            families = defaultdict(Counter)
            for r in group:
                actual = r["label"]
                prediction = r["decisions"][policy]
                outcome = (
                    ("abstain_positive" if actual else "abstain_negative")
                    if prediction is None
                    else ("tp" if prediction else "fn")
                    if actual
                    else ("fp" if prediction else "tn")
                )
                c[outcome] += 1
                c["positive" if actual else "negative"] += 1
                families[r["family"]][outcome] += 1
                families[r["family"]]["pos" if actual else "neg"] += 1
                if policy.startswith("hybrid_"):
                    assert prediction == (
                        True
                        if r["score"] >= int(policy[-1])
                        else r["decisions"]["guard"]
                    )
                if policy == "selected":
                    assert prediction == r["decisions"][summary["selected_policy"]]
            for key in [
                "tp",
                "tn",
                "fp",
                "fn",
                "positive",
                "negative",
                "abstain_positive",
                "abstain_negative",
            ]:
                assert c[key] == met[key], (scope, policy, key)
            scores = [
                v["tp"] / v["pos"] * v["tn"] / v["neg"] for v in families.values()
            ]
            assert abs(sum(scores) / len(scores) - met["macro_gmean2"]) < 1e-12
    guard = summary["summaries"]["test"]["guard"]
    selected = summary["summaries"]["test"]["selected"]
    assert (
        abs(
            summary["primary"]["macro_gmean2_delta"]
            - (selected["macro_gmean2"] - guard["macro_gmean2"])
        )
        < 1e-12
    )
    assert (
        abs(
            summary["primary"]["fpr_delta"]
            - (selected["fp"] - guard["fp"]) / guard["negative"]
        )
        < 1e-12
    )
    report = {
        "status": "pass",
        "method": "separate extraction, input hashes, joins, group split and confusion-count implementation; no study imports",
        "released_decisions_checked": checked,
        "cohort_rows_checked": len(rows),
        "monitor_paths": len(summary["inputs"]),
        "scored_metric_rows": sum(len(v) for v in summary["summaries"].values()),
        "dev_test_base_overlap": 0,
        "paper_cells_within_printed_rounding": sum(
            r["within_paper_rounding"] for r in summary["paper_replay"]
        ),
        "paper_cells_checked": len(summary["paper_replay"]),
        "limitations": "Verifies replay arithmetic and source integrity, not the authors execution labels or model checkpoint equivalence.",
    }
    (ROOT / "results/validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
