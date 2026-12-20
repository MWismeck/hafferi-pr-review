import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import scoreboard  # noqa: E402

ANSWER_KEY = """# planted problems; c3 is a control
- id: G01
  case: "c1"
  file: app/a.ts
  lines: [3, 5]
  category: vulnerability
  severity: critical
  description: "SQL injection: value # with hash and 'quotes'"
  expected_from: both

- id: G02
  case: "c2"
  file: app/b.json
  lines: [1, 1]
  category: secret
  severity: high
  description: "password"
  expected_from: ai  # trailing note
"""


def finding(row_id, case, stack, verdict, answer_id="", round_id="1", severity_ok="", usefulness=""):
    return scoreboard.Finding(row_id, case, round_id, stack, f"https://x/{row_id}", answer_id, verdict,
                          severity_ok, usefulness)


def run(case, stack, minutes, round_id="1", cost=None):
    return scoreboard.Run(case, round_id, stack, f"https://x/{stack}/{case}/{round_id}", minutes, cost)


ITEMS = [scoreboard.Item(e["id"], e["case"], e["category"], e["severity"], e["expected_from"])
         for e in scoreboard.parse_answer_key(ANSWER_KEY)]
FINDINGS = [
    finding("f1", "c1", "free", "caught", "G01", severity_ok="yes", usefulness="2"),
    finding("f2", "c1", "free", "noise", usefulness="0"),
    finding("f3", "c3", "free", "false_positive", usefulness="0"),
    finding("b1", "c1", "claude", "caught", "G01", severity_ok="no", usefulness="2"),
    finding("b2", "c2", "claude", "caught", "G02", severity_ok="yes", usefulness="2"),
    finding("b3", "c2", "claude", "real_extra", usefulness="1"),
]
RUNS = [
    run("c1", "free", 2.0), run("c2", "free", 3.0), run("c3", "free", 4.0),
    run("c1", "claude", 1.0, cost=0.05), run("c2", "claude", 5.0, cost=0.07), run("c3", "claude", 1.0, cost=0.03),
]


class AnswerKeyTest(unittest.TestCase):
    def test_parses_flat_entries(self):
        first, second = scoreboard.parse_answer_key(ANSWER_KEY)
        self.assertEqual(first["lines"], [3, 5])
        self.assertEqual(first["description"], "SQL injection: value # with hash and 'quotes'")
        self.assertEqual(second["case"], "c2")
        self.assertEqual(second["expected_from"], "ai")

    def test_rejects_lines_outside_entries(self):
        with self.assertRaises(ValueError):
            scoreboard.parse_answer_key("case: c1\n")


class ScoreTest(unittest.TestCase):
    def test_hand_computed_free(self):
        m = scoreboard.score(ITEMS, FINDINGS, RUNS, "free")
        self.assertEqual((m.hits, m.planted, m.real, m.findings, m.prs), (1, 2, 1, 3, 3))
        self.assertAlmostEqual(m.recall, 0.5)
        self.assertAlmostEqual(m.precision, 1 / 3)
        self.assertAlmostEqual(m.f1, 0.4)
        self.assertAlmostEqual(m.noise_per_pr, 2 / 3)
        self.assertAlmostEqual(m.usefulness, 2 / 3)
        self.assertEqual(m.severity_ok, 1.0)
        self.assertEqual(m.median_minutes, 3.0)
        self.assertIsNone(m.cost_per_pr)

    def test_hand_computed_claude(self):
        m = scoreboard.score(ITEMS, FINDINGS, RUNS, "claude")
        self.assertEqual((m.recall, m.precision, m.f1), (1.0, 1.0, 1.0))
        self.assertEqual(m.noise_per_pr, 0.0)
        self.assertAlmostEqual(m.severity_ok, 0.5)
        self.assertAlmostEqual(m.cost_per_pr, 0.05)

    def test_hand_computed_combined(self):
        m = scoreboard.score(ITEMS, FINDINGS, RUNS, scoreboard.COMBINED)
        self.assertEqual((m.hits, m.real, m.findings, m.prs), (2, 4, 6, 3))
        self.assertAlmostEqual(m.recall, 1.0)
        self.assertAlmostEqual(m.precision, 2 / 3)
        self.assertAlmostEqual(m.f1, 0.8)
        self.assertEqual(m.median_minutes, 4.0)

    def test_unscored_findings_are_left_out(self):
        m = scoreboard.score(ITEMS, FINDINGS + [finding("f9", "c2", "free", "")], RUNS, "free")
        self.assertEqual((m.findings, m.real), (3, 1))
        self.assertAlmostEqual(m.precision, 1 / 3)

    def test_no_findings_gives_zero_recall_and_no_precision(self):
        m = scoreboard.score(ITEMS, [], RUNS, "free")
        self.assertEqual(m.recall, 0.0)
        self.assertIsNone(m.precision)
        self.assertIsNone(m.f1)

    def test_category_recall(self):
        self.assertEqual(scoreboard.category_recall(ITEMS, FINDINGS, RUNS, "free"),
                         {"secret": 0.0, "vulnerability": 1.0})

    def test_consistency_needs_two_rounds(self):
        self.assertIsNone(scoreboard.consistency(ITEMS, FINDINGS, RUNS, "free"))
        runs = RUNS + [run(c, s, 1.0, round_id="2") for c in ("c1", "c2", "c3") for s in scoreboard.STACKS]
        findings = FINDINGS + [finding("b4", "c2", "claude", "caught", "G02", round_id="2")]
        self.assertAlmostEqual(scoreboard.consistency(ITEMS, findings, runs, "claude"), 0.5)
        self.assertEqual(scoreboard.consistency(ITEMS, findings, runs, "free"), 0.0)


class ValidateTest(unittest.TestCase):
    def test_accepts_valid_scores(self):
        scoreboard.validate(FINDINGS, ITEMS)

    def test_rejects_bad_scores(self):
        cases = [
            finding("x", "c1", "free", "maybe"),
            finding("x", "c1", "free", "caught", "G99"),
            finding("x", "c1", "free", "caught", "G02"),
            finding("x", "c1", "free", "noise", usefulness="3"),
            finding("x", "c1", "free", "caught", "G01", severity_ok="maybe"),
        ]
        for bad in cases:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                scoreboard.validate([bad], ITEMS)


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


class MainTest(unittest.TestCase):
    def test_writes_scoreboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "answer-key.yaml").write_text(ANSWER_KEY, encoding="utf-8")
            write_csv(root / "findings.csv", [
                {"row_id": f.row_id, "case": f.case, "round": f.round, "stack": f.stack,
                 "comment_url": f.link} for f in FINDINGS])
            write_csv(root / "to-score.csv", [
                {"row_id": f.row_id, "case": f.case, "round": f.round, "answer_id": f.answer_id,
                 "verdict": f.verdict, "severity_ok": f.severity_ok, "usefulness": f.usefulness}
                for f in FINDINGS])
            write_csv(root / "runs.csv", [
                {"case": r.case, "round": r.round, "stack": r.stack, "url": r.url, "minutes": r.minutes}
                for r in RUNS])
            code = scoreboard.main(["--results", str(root), "--answer-key", str(root / "answer-key.yaml")])
            self.assertEqual(code, 0)
            text = (root / "SCOREBOARD.md").read_text(encoding="utf-8")
            self.assertIn("| F1 | 40.0% | 100.0% | 80.0% |", text)
            self.assertIn("[yes](https://x/b2)", text)
            self.assertIn("[no](https://x/free/c2/1)", text)
            self.assertNotIn("Cost per PR", text)
            self.assertNotIn("not scored", text)

            write_csv(root / "outro.csv", [
                {"row_id": "b2", "answer_id": "", "verdict": "noise", "severity_ok": "",
                 "usefulness": "0", "rationale": "x"}])
            code = scoreboard.main(["--results", str(root), "--answer-key", str(root / "answer-key.yaml"),
                                "--scores", str(root / "outro.csv"), "--out", str(root / "OUTRO.md")])
            self.assertEqual(code, 0)
            other = (root / "OUTRO.md").read_text(encoding="utf-8")
            self.assertIn("5 findings are not scored yet", other)

            write_csv(root / "ruim.csv", [{"row_id": "zz", "verdict": "noise"}])
            code = scoreboard.main(["--results", str(root), "--answer-key", str(root / "answer-key.yaml"),
                                "--scores", str(root / "ruim.csv"), "--out", str(root / "RUIM.md")])
            self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
