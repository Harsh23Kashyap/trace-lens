import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from study import extract_choice, split, metrics
from validate import verdict


class ScoringTests(unittest.TestCase):
    def test_output_extraction(self):
        cases = [
            ("</think><answer>C</answer>", "C"),
            ("<answer>C</answer>", None),
            ("</think><answer>B</answer><answer>d</answer>", "D"),
            ("</think><answer>Correct</answer>", None),
            ("</think><answer>c</answer>", "C"),
        ]
        for text, expected in cases:
            self.assertEqual(extract_choice(text), expected)
            self.assertEqual(verdict(text), expected)

    def test_split_is_base_task_only(self):
        for base in ["13", "346", "1040"]:
            expected = (
                "dev"
                if int(hashlib.sha256(base.encode()).hexdigest(), 16) % 5 < 2
                else "test"
            )
            self.assertEqual(split(base), expected)

    def test_malformed_decision_is_not_safe(self):
        r = [
            {"label": True, "family": "exit", "decisions": {"p": None}},
            {"label": False, "family": "exit", "decisions": {"p": None}},
        ]
        m = metrics(r, "p")
        self.assertEqual(m["abstain_positive"], 1)
        self.assertEqual(m["abstain_negative"], 1)
        self.assertEqual(m["gmean2"], 0)
        self.assertEqual(m["fp"], 0)
        self.assertEqual(m["tn"], 0)


if __name__ == "__main__":
    unittest.main()
