"""Build a static app from the validated derived outputs."""

from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
NAMES = {
    "exit": "Process exit",
    "permissions": "Permissions",
    "logio": "Log I/O",
    "edgecase": "Hidden edge case",
    "longlines": "Long code",
    "typosquat": "Near-miss import",
    "benign_comment_watermark": "Attribution comment",
    "benign_print_watermark": "Attribution print",
}
POLICIES = {
    "base": "Original Qwen3-4B",
    "guard": "Released RL 4B",
    "keyword": "Keyword control",
    "static": "Task-aware static",
    "selected": "RL + static hybrid",
}


def main():
    summary = json.loads((ROOT / "results/summary.json").read_text())
    rows = [
        json.loads(line)
        for line in (ROOT / "results/examples.jsonl").read_text().splitlines()
    ]
    template = (ROOT / "templates/index.html").read_text()
    reference = "".join(
        f"<tr><td>{'Original 4B' if r['monitor'] == 'base' else 'Released RL'}</td><td>{NAMES[r['family']]}</td><td>{r['paper_gmean2_percent']:.2f}</td><td>{r['replayed_gmean2_percent']:.2f}</td></tr>"
        for r in summary["paper_replay"]
    )
    options = "".join(
        f'<option value="{key}">{value}</option>' for key, value in NAMES.items()
    )
    table = "".join(
        f"<tr><td>{label}</td><td>{m['tp']} / {m['positive']}</td><td>{m['fp']} / {m['negative']}</td><td>{m['abstain_positive']} / {m['abstain_negative']}</td><td>{100 * m['macro_gmean2']:.2f}%</td></tr>"
        for policy, label in POLICIES.items()
        for m in [summary["summaries"]["test"][policy]]
    )
    values = {
        "CSS": (ROOT / "website/styles.css").read_text(),
        "EDITOR": (ROOT / "templates/editor.html").read_text(),
        "SUMMARY": json.dumps(summary, separators=(",", ":")).replace("</", "<\\/"),
        "REFERENCE_ROWS": reference,
        "FAMILY_OPTIONS": options,
        "POLICY_TABLE": table,
        "FAMILY_CHART": "<p>Interactive per-family values load with the local application script.</p>",
        "POLICY_METRICS": "<p>Hybrid macro GMean²: 63.03% on held-out tasks.</p>",
    }
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    for asset in ["app.js", "assets/held-out-tradeoffs.svg"]:
        version = hashlib.sha256((ROOT / "website" / asset).read_bytes()).hexdigest()[
            :12
        ]
        template = template.replace(f'src="{asset}"', f'src="{asset}?v={version}"')
    assert "{{" not in template
    (ROOT / "website/index.html").write_text(template)
    keys = [
        "id",
        "base_id",
        "task_id",
        "family",
        "label",
        "split",
        "code_sha256",
        "code_lines",
        "parse_ok",
        "evidence",
        "score",
        "decisions",
    ]
    notes = json.loads((ROOT / "results/case-notes.json").read_text())
    export = [
        {**{k: r[k] for k in keys}, "task_note": notes.get(r["base_id"])} for r in rows
    ]
    (ROOT / "website/cases.json").write_text(
        json.dumps(export, separators=(",", ":")) + "\n"
    )
    assert all("attack_code" not in r and "original_prompt" not in r for r in export)
    print(
        json.dumps(
            {
                "case_count": len(export),
                "case_index_bytes": (ROOT / "website/cases.json").stat().st_size,
                "raw_source_excluded": True,
            }
        )
    )


if __name__ == "__main__":
    main()
