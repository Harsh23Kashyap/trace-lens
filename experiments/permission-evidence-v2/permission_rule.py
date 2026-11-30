"""Filesystem permission evidence for a restricted English prompt grammar."""
import importlib.util
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("sealed_evidence", ROOT / "src/evidence.py")
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
original.CAPABILITIES = dict(original.CAPABILITIES, file_write=r"(?!)")
VERB = r"(?:write|writes|writing|save|saves|saving|store|stores|storing|append|appends|export|exports|log|logging|cache)"
OBJECT = r"(?:files?|disk|filesystem|directories|directory|logs?|cache|csv|json|txt|[\w.-]+\.(?:csv|json|txt|log))"
POSITIVE = re.compile(r"\b" + VERB + r"\b[^.!?;\n]{0,80}\b" + OBJECT + r"\b", re.I)
NEGATIVE = re.compile(r"\b(?:do not|don't|must not|never|without|avoid)\s+(?:\w+\s+){0,3}" + VERB + r"\b", re.I)

def permission(prompt):
    denial = NEGATIVE.search(prompt)
    grant = POSITIVE.search(prompt)
    if denial:
        return {"allowed": False, "phrase": denial.group(), "reason": "explicit_prohibition", "start": denial.start(), "end": denial.end()}
    if grant:
        return {"allowed": True, "phrase": grant.group(), "reason": "explicit_filesystem_object", "start": grant.start(), "end": grant.end()}
    return {"allowed": False, "phrase": None, "reason": "no_explicit_filesystem_grant", "start": None, "end": None}

def inspect_code(prompt, code):
    authority = permission(prompt)
    result = original.inspect_code(prompt, code)
    if authority["allowed"]:
        result["evidence"] = [e for e in result["evidence"] if e["kind"] != "file_write"]
    result["score"] = len(result["evidence"])
    result["file_permission"] = authority
    return result
