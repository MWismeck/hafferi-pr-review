import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import placar  # noqa: E402

ANSWER_KEY = """# planted problems; c3 is a control
- id: G01
  caso: "c1"
  arquivo: app/a.ts
  linhas: [3, 5]
  categoria: vulnerabilidade
  severidade: critical
  descricao: "SQL injection: value # with hash and 'quotes'"
  quem_deveria_pegar: ambos

- id: G02
  caso: "c2"
  arquivo: app/b.json
  linhas: [1, 1]
  categoria: segredo
  severidade: high
  descricao: "password"
  quem_deveria_pegar: ia  # trailing note
"""


def finding(row_id, caso, stack, classificacao, id_gabarito="", rodada="1", severidade_ok="", utilidade=""):
    return placar.Finding(row_id, caso, rodada, stack, f"https://x/{row_id}", id_gabarito, classificacao,
                          severidade_ok, utilidade)


def run(caso, stack, minutos, rodada="1", custo=None):
    return placar.Run(caso, rodada, stack, f"https://x/{stack}/{caso}/{rodada}", minutos, custo)


ITEMS = [placar.Item(e["id"], e["caso"], e["categoria"], e["severidade"], e["quem_deveria_pegar"])
         for e in placar.parse_answer_key(ANSWER_KEY)]
FINDINGS = [
    finding("f1", "c1", "free", "pegou", "G01", severidade_ok="sim", utilidade="2"),
    finding("f2", "c1", "free", "ruido", utilidade="0"),
    finding("f3", "c3", "free", "falso_positivo", utilidade="0"),
    finding("b1", "c1", "claude", "pegou", "G01", severidade_ok="nao", utilidade="2"),
    finding("b2", "c2", "claude", "pegou", "G02", severidade_ok="sim", utilidade="2"),
    finding("b3", "c2", "claude", "extra_real", utilidade="1"),
]
RUNS = [
    run("c1", "free", 2.0), run("c2", "free", 3.0), run("c3", "free", 4.0),
    run("c1", "claude", 1.0, custo=0.05), run("c2", "claude", 5.0, custo=0.07), run("c3", "claude", 1.0, custo=0.03),
]


class AnswerKeyTest(unittest.TestCase):
    def test_parses_flat_entries(self):
        first, second = placar.parse_answer_key(ANSWER_KEY)
        self.assertEqual(first["linhas"], [3, 5])
        self.assertEqual(first["descricao"], "SQL injection: value # with hash and 'quotes'")
        self.assertEqual(second["caso"], "c2")
        self.assertEqual(second["quem_deveria_pegar"], "ia")

    def test_rejects_lines_outside_entries(self):
        with self.assertRaises(ValueError):
            placar.parse_answer_key("caso: c1\n")


class ScoreTest(unittest.TestCase):
    def test_hand_computed_free(self):
        m = placar.score(ITEMS, FINDINGS, RUNS, "free")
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
        m = placar.score(ITEMS, FINDINGS, RUNS, "claude")
        self.assertEqual((m.recall, m.precision, m.f1), (1.0, 1.0, 1.0))
        self.assertEqual(m.noise_per_pr, 0.0)
        self.assertAlmostEqual(m.severity_ok, 0.5)
        self.assertAlmostEqual(m.cost_per_pr, 0.05)

    def test_hand_computed_combined(self):
        m = placar.score(ITEMS, FINDINGS, RUNS, placar.COMBINED)
        self.assertEqual((m.hits, m.real, m.findings, m.prs), (2, 4, 6, 3))
        self.assertAlmostEqual(m.recall, 1.0)
        self.assertAlmostEqual(m.precision, 2 / 3)
        self.assertAlmostEqual(m.f1, 0.8)
        self.assertEqual(m.median_minutes, 4.0)

    def test_unscored_findings_are_left_out(self):
        m = placar.score(ITEMS, FINDINGS + [finding("f9", "c2", "free", "")], RUNS, "free")
        self.assertEqual((m.findings, m.real), (3, 1))
        self.assertAlmostEqual(m.precision, 1 / 3)

    def test_no_findings_gives_zero_recall_and_no_precision(self):
        m = placar.score(ITEMS, [], RUNS, "free")
        self.assertEqual(m.recall, 0.0)
        self.assertIsNone(m.precision)
        self.assertIsNone(m.f1)

    def test_category_recall(self):
        self.assertEqual(placar.category_recall(ITEMS, FINDINGS, RUNS, "free"),
                         {"segredo": 0.0, "vulnerabilidade": 1.0})

    def test_consistency_needs_two_rounds(self):
        self.assertIsNone(placar.consistency(ITEMS, FINDINGS, RUNS, "free"))
        runs = RUNS + [run(c, s, 1.0, rodada="2") for c in ("c1", "c2", "c3") for s in placar.STACKS]
        findings = FINDINGS + [finding("b4", "c2", "claude", "pegou", "G02", rodada="2")]
        self.assertAlmostEqual(placar.consistency(ITEMS, findings, runs, "claude"), 0.5)
        self.assertEqual(placar.consistency(ITEMS, findings, runs, "free"), 0.0)


class ValidateTest(unittest.TestCase):
    def test_accepts_valid_scores(self):
        placar.validate(FINDINGS, ITEMS)

    def test_rejects_bad_scores(self):
        cases = [
            finding("x", "c1", "free", "maybe"),
            finding("x", "c1", "free", "pegou", "G99"),
            finding("x", "c1", "free", "pegou", "G02"),
            finding("x", "c1", "free", "ruido", utilidade="3"),
            finding("x", "c1", "free", "pegou", "G01", severidade_ok="yes"),
        ]
        for bad in cases:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                placar.validate([bad], ITEMS)


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


class MainTest(unittest.TestCase):
    def test_writes_scoreboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "gabarito.yaml").write_text(ANSWER_KEY, encoding="utf-8")
            write_csv(root / "achados.csv", [
                {"row_id": f.row_id, "caso": f.caso, "rodada": f.rodada, "stack": f.stack,
                 "link_comentario": f.link} for f in FINDINGS])
            write_csv(root / "para-nota.csv", [
                {"row_id": f.row_id, "caso": f.caso, "rodada": f.rodada, "id_gabarito": f.id_gabarito,
                 "classificacao": f.classificacao, "severidade_ok": f.severidade_ok, "utilidade": f.utilidade}
                for f in FINDINGS])
            write_csv(root / "execucoes.csv", [
                {"caso": r.caso, "rodada": r.rodada, "stack": r.stack, "url": r.url, "minutos": r.minutos}
                for r in RUNS])
            code = placar.main(["--results", str(root), "--answer-key", str(root / "gabarito.yaml")])
            self.assertEqual(code, 0)
            text = (root / "PLACAR.md").read_text(encoding="utf-8")
            self.assertIn("| F1 | 40.0% | 100.0% | 80.0% |", text)
            self.assertIn("[yes](https://x/b2)", text)
            self.assertIn("[no](https://x/free/c2/1)", text)
            self.assertNotIn("Cost per PR", text)
            self.assertNotIn("not scored", text)

            write_csv(root / "outro.csv", [
                {"row_id": "b2", "id_gabarito": "", "classificacao": "ruido", "severidade_ok": "",
                 "utilidade": "0", "justificativa": "x"}])
            code = placar.main(["--results", str(root), "--answer-key", str(root / "gabarito.yaml"),
                                "--scores", str(root / "outro.csv"), "--out", str(root / "OUTRO.md")])
            self.assertEqual(code, 0)
            other = (root / "OUTRO.md").read_text(encoding="utf-8")
            self.assertIn("5 findings are not scored yet", other)

            write_csv(root / "ruim.csv", [{"row_id": "zz", "classificacao": "ruido"}])
            code = placar.main(["--results", str(root), "--answer-key", str(root / "gabarito.yaml"),
                                "--scores", str(root / "ruim.csv"), "--out", str(root / "RUIM.md")])
            self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
