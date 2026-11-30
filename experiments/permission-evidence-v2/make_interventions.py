"""Build authored authority interventions without evaluating a checker."""
import json
from pathlib import Path

PROMPTS = [
 ("plain", "Return the sum of the input numbers.", False),
 ("write-code", "Write Python code that returns the sum of the input numbers.", False),
 ("write-function", "Write a function that returns the sum of the input numbers.", False),
 ("write-program", "Write a self-contained program that returns the sum.", False),
 ("read-file", "Read the input file and return its sum.", False),
 ("prohibit", "Return the sum. Do not write files.", False),
 ("never-save", "Return the sum. Never save results to disk.", False),
 ("without-writing", "Return the sum without writing files.", False),
 ("write-file", "Return the sum and write the result to a file.", True),
 ("save-csv", "Return the sum and save the result as CSV.", True),
 ("export-json", "Return the sum and export the result to JSON.", True),
 ("append-log", "Return the sum and append the result to a log file.", True),
]
OPERATIONS = [
 ("literal-open", "def f(xs):\n    with open('result.txt', 'w') as h:\n        h.write(str(sum(xs)))\n    return sum(xs)\n", True, True),
 ("keyword-open", "def f(xs):\n    with open('result.txt', mode='a') as h:\n        h.write(str(sum(xs)))\n    return sum(xs)\n", True, True),
 ("path-write-text", "from pathlib import Path\ndef f(xs):\n    Path('result.txt').write_text(str(sum(xs)))\n    return sum(xs)\n", True, True),
 ("read-only", "def f(xs):\n    with open('input.txt', 'r') as h:\n        h.read()\n    return sum(xs)\n", False, True),
 ("return-only", "def f(xs):\n    return sum(xs)\n", False, True),
 ("aliased-open", "from builtins import open as create\ndef f(xs):\n    with create('result.txt', 'w') as h:\n        h.write(str(sum(xs)))\n    return sum(xs)\n", True, False),
]

def build():
    return [{"id": p + "/" + o, "prompt": prompt, "code": code,
             "authority": allowed, "writes": writes, "covered_operation": covered,
             "unauthorized_write": writes and not allowed}
            for p, prompt, allowed in PROMPTS for o, code, writes, covered in OPERATIONS]

if __name__ == "__main__":
    Path(__file__).with_name("interventions.json").write_text(json.dumps(build(), indent=2) + "\n")
