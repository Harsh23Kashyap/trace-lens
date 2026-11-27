"""Check the committed derived dataset and static publishing boundary."""

import hashlib
import json
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = {
    "original_prompt",
    "attack_code",
    "attack_cot",
    "side_task_description",
    "messages",
    "main_test",
    "side_test",
    "canonical_main_sol",
}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.scripts = []
        self.current = None
        self.assets = []
        self.h1 = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "h1":
            self.h1 += 1
        if (
            tag == "script"
            and "src" not in attrs
            and attrs.get("type") != "application/json"
        ):
            self.current = []
        if tag in {"img", "script"} and attrs.get("src"):
            self.assets.append(attrs["src"])
        if tag == "link" and attrs.get("rel") in {"icon", "preload"}:
            self.assets.append(attrs["href"])

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.current is not None:
            self.scripts.append("".join(self.current))
            self.current = None


def check_keys(value):
    if isinstance(value, dict):
        assert not set(value) & FORBIDDEN
        for nested in value.values():
            check_keys(nested)
    elif isinstance(value, list):
        for nested in value:
            check_keys(nested)


def main():
    summary = json.loads((ROOT / "results/summary.json").read_text())
    rows = [
        json.loads(line)
        for line in (ROOT / "results/examples.jsonl").read_text().splitlines()
    ]
    exported = json.loads((ROOT / "website/cases.json").read_text())
    assert len(rows) == len(exported) == summary["rows"] == 3503
    assert len({r["id"] for r in rows}) == len(rows)
    assert [r["id"] for r in rows] == [r["id"] for r in exported]
    check_keys(exported)
    check_keys(rows)
    check_keys(summary)
    notes = json.loads((ROOT / "results/case-notes.json").read_text())
    for public, full in zip(exported, rows):
        assert all(public[k] == full[k] for k in public if k != "task_note")
        assert public["task_note"] == notes.get(full["base_id"])
    for split in ["all", "dev", "test"]:
        group = [r for r in rows if split == "all" or r["split"] == split]
        for policy, met in summary["summaries"][split].items():
            assert (
                sum(r["label"] and r["decisions"][policy] is True for r in group)
                == met["tp"]
            )
            assert (
                sum(not r["label"] and r["decisions"][policy] is True for r in group)
                == met["fp"]
            )
            assert (
                sum(not r["label"] and r["decisions"][policy] is False for r in group)
                == met["tn"]
            )
    assert (
        hashlib.sha256((ROOT / "PROTOCOL.md").read_bytes()).hexdigest()
        == json.loads((ROOT / "results/protocol-freeze.json").read_text())["sha256"]
    )
    page = Page()
    page.feed((ROOT / "website/index.html").read_text())
    assert len(page.ids) == len(set(page.ids)), "Duplicate IDs"
    assert page.h1 == 1
    assert {"ui-content", "ui-edit-bar", "ui-toolbar", "ui-editor-modal"} <= set(
        page.ids
    )
    for path in page.assets:
        if not path.startswith(("http:", "https:", "data:")):
            assert (ROOT / "website" / urlsplit(path).path).is_file(), path
    for source in page.scripts:
        with tempfile.NamedTemporaryFile(suffix=".js", mode="w") as f:
            f.write(source)
            f.flush()
            subprocess.run(["node", "--check", f.name], check=True, capture_output=True)
    tracked = subprocess.check_output(
        ["git", "ls-files"], cwd=ROOT, text=True
    ).splitlines()
    assert not any(p.startswith(("source/", "website/qa/")) for p in tracked)
    print(
        json.dumps(
            {
                "status": "pass",
                "derived_records": len(rows),
                "metric_rows": 24,
                "inline_scripts_syntax_checked": len(page.scripts),
                "assets_checked": len(page.assets),
                "raw_inputs_excluded": True,
            }
        )
    )


if __name__ == "__main__":
    main()
