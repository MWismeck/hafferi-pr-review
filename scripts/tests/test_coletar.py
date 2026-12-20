import csv
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import coletar  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def load(name: str):
    data = json.loads((FIXTURES / name).read_text(encoding="utf-8"))
    return [item for page in data for item in page] if name.endswith(
        ("review_comments.json", "issue_comments.json", "reviews.json", "code_scanning.json")
    ) else data


def bot(login):
    return {"login": login, "type": "Bot"}


SYNTHETIC = {
    "pull": {"created_at": "2026-12-20T10:00:00Z", "head": {"sha": "abc"}},
    "review_comments": [
        {"user": bot("codeant-ai[bot]"), "path": "app/src/a.ts", "line": 33, "body": "**CodeAnt** found SQL injection",
         "html_url": "https://github.com/o/r/pull/2#discussion_r1", "created_at": "2026-12-20T10:02:00Z",
         "updated_at": "2026-12-20T10:02:00Z"},
        {"user": bot("github-actions[bot]"), "path": "app/config/k.pem", "line": None, "original_line": 1,
         "body": "Gitleaks found a private key", "html_url": "https://github.com/o/r/pull/2#discussion_r2",
         "created_at": "2026-12-20T10:01:00Z", "updated_at": "2026-12-20T10:01:00Z"},
        {"user": bot("github-advanced-security[bot]"), "path": "deploy/k8s/c.yaml", "line": 40,
         "body": "## Trivy / Privileged", "html_url": "https://github.com/o/r/pull/2#discussion_r3",
         "created_at": "2026-12-20T10:06:10Z", "updated_at": "2026-12-20T10:06:10Z"},
    ],
    "issue_comments": [
        {"user": {"login": "someone", "type": "User"}, "body": "LGTM", "html_url": "https://github.com/o/r/pull/2#c1",
         "created_at": "2026-12-20T10:03:00Z", "updated_at": "2026-12-20T10:03:00Z"},
        {"user": bot("codeant-ai[bot]"), "body": "## CodeAnt PR Risk\nLow", "html_url": "https://github.com/o/r/pull/2#c2",
         "created_at": "2026-12-20T10:04:00Z", "updated_at": "2026-12-20T10:09:00Z"},
        {"user": bot("github-actions[bot]"), "body": "<h1>Dependency Review</h1> moment 2.29.3 GHSA-wc69-rhjr-hc9g",
         "html_url": "https://github.com/o/r/pull/2#c3", "created_at": "2026-12-20T10:01:30Z",
         "updated_at": "2026-12-20T10:01:30Z"},
    ],
    "reviews": [
        {"user": bot("claude[bot]"), "body": "", "html_url": "https://github.com/o/r/pull/2#r1",
         "submitted_at": "2026-12-20T10:05:00Z"},
    ],
    "check_runs": [
        {"name": "trivy", "completed_at": "2026-12-20T10:06:30Z"},
        {"name": "semgrep", "completed_at": None},
    ],
    "code_scanning": [
        {"state": "open", "tool": {"name": "Trivy"}, "rule": {"id": "AVD-KSV-0017", "severity": "error",
         "description": "Privileged"}, "most_recent_instance": {"location": {"path": "deploy/k8s/c.yaml",
         "start_line": 38}, "message": {"text": "Container is privileged"}},
         "html_url": "https://github.com/o/r/security/code-scanning/7", "created_at": "2026-12-20T10:06:00Z"},
        {"state": "dismissed", "tool": {"name": "Trivy"}, "rule": {}, "most_recent_instance": {},
         "html_url": "https://github.com/o/r/security/code-scanning/8", "created_at": "2026-12-20T10:06:00Z"},
    ],
}


CLAUDE_LOG = (
    'review\tRun claude\t2026-12-19T22:39:04.3150687Z   "type": "result",\n'
    'review\tRun claude\t2026-12-19T22:39:04.3151856Z   "total_cost_usd": 0.04774697500000001,\n'
)


class CostTest(unittest.TestCase):
    def test_reads_total_cost_from_the_run_log(self):
        self.assertEqual(coletar.cost_from_log(CLAUDE_LOG), 0.0477)
        self.assertEqual(coletar.cost_from_log(CLAUDE_LOG + CLAUDE_LOG), 0.0955)
        self.assertIsNone(coletar.cost_from_log("no result line"))


class FixtureApi:
    def __init__(self, routes):
        self.routes = routes

    def _match(self, path):
        for pattern, value in self.routes.items():
            if re.search(pattern, path):
                return value
        raise RuntimeError(f"no fixture for {path}")

    def get(self, path):
        return self._match(path)

    def get_all(self, path):
        return self._match(path)

    def run_log(self, repo, run_id):
        return self._match(f"{repo}/logs/{run_id}")


def smoke_routes(stack, number):
    base = f"smoke-{stack}/"
    return {
        rf"hafferi-pr-review-{stack}/pulls/{number}$": load(base + "pull.json"),
        rf"hafferi-pr-review-{stack}/pulls/{number}/comments": load(base + "review_comments.json"),
        rf"hafferi-pr-review-{stack}/issues/{number}/comments": load(base + "issue_comments.json"),
        rf"hafferi-pr-review-{stack}/pulls/{number}/reviews": load(base + "reviews.json"),
        rf"hafferi-pr-review-{stack}/commits/.+/check-runs": load(base + "check_runs.json"),
        rf"hafferi-pr-review-{stack}/code-scanning": load(base + "code_scanning.json"),
    }


class SmokeFixtureTest(unittest.TestCase):
    def raw(self, stack):
        api = FixtureApi(smoke_routes(stack, 1))
        pr = coletar.PullRequest("00-smoke", "1", stack, f"MWismeck/hafferi-pr-review-{stack}", "1", "u")
        return coletar.fetch_raw(api, pr)

    def test_clean_pr_has_only_meta_comments(self):
        for stack in ("free", "claude"):
            with self.subTest(stack=stack):
                self.assertEqual(coletar.extract_findings(self.raw(stack)), [])

    def test_minutes_until_the_stack_finished(self):
        free = coletar.minutes_to_finish(self.raw("free"))
        claude = coletar.minutes_to_finish(self.raw("claude"))
        self.assertGreater(free, 1.0)
        self.assertLess(free, 10.0)
        self.assertAlmostEqual(claude, 1.1, delta=0.2)


class ExtractFindingsTest(unittest.TestCase):
    def test_keeps_findings_and_drops_meta_humans_mirrors_and_closed_alerts(self):
        findings = coletar.extract_findings(SYNTHETIC)
        summary = sorted((f.tipo, f.fonte, f.arquivo, f.linha) for f in findings)
        self.assertEqual(summary, [
            ("alert", "code-scanning:Trivy", "deploy/k8s/c.yaml", "38"),
            ("comment", "github-actions[bot]", "", ""),
            ("inline", "codeant-ai[bot]", "app/src/a.ts", "33"),
            ("inline", "github-actions[bot]", "app/config/k.pem", "1"),
        ])

    def test_minutes_use_the_latest_check_or_bot_comment(self):
        self.assertEqual(coletar.minutes_to_finish(SYNTHETIC), 9.0)

    def test_pending_until_every_check_completes(self):
        self.assertFalse(coletar.is_finished(SYNTHETIC))
        self.assertFalse(coletar.is_finished({**SYNTHETIC, "check_runs": []}))
        done = {**SYNTHETIC, "check_runs": [{"name": "trivy", "completed_at": "2026-12-20T10:06:30Z"}]}
        self.assertTrue(coletar.is_finished(done))

    def test_minutes_without_activity(self):
        raw = {**SYNTHETIC, "check_runs": [], "issue_comments": [], "review_comments": []}
        self.assertIsNone(coletar.minutes_to_finish(raw))


class BlindTextTest(unittest.TestCase):
    def test_removes_tool_names_links_and_markup(self):
        text = coletar.blind_text(
            '## <img src="https://x/codeant.svg"/> CodeAnt-AI says ![b](https://img)\n\n'
            "See https://semgrep.dev/r/x — Claude, Trivy and Gitleaks agree, per CLAUDE.md and REGRAS.md. <!-- marker -->"
        )
        self.assertNotRegex(text.lower(), r"codeant|semgrep|claude|trivy|gitleaks|regras|https?://|<|marker")
        self.assertEqual(text.count("[rules]"), 2)
        self.assertIn("[tool]", text)
        self.assertIn("[link]", text)


    def test_drops_agent_prompts_badges_and_feedback_links(self):
        text = coletar.blind_text(
            "**Suggestion:** hostPath is writable.\n\n"
            "[![Fix in IDE](https://x/badge.svg)](https://x/fix?id=1) [![Other](https://x/b.svg)](https://x/o)\n"
            "<details>\n<summary><b>Prompt for AI Agent 🤖 </b></summary>\n\n```mdx\nThis is a comment\n```\n</details>\n"
            "<a href='https://x/feedback?reaction=like'>👍</a> | <a href='https://x/feedback?reaction=dislike'>👎</a>"
        )
        self.assertEqual(text, "**Suggestion:** hostPath is writable.")


class RowIdTest(unittest.TestCase):
    def test_same_alert_in_two_pull_requests_gets_two_ids(self):
        alert = "https://github.com/o/r/security/code-scanning/7"
        self.assertNotEqual(coletar.row_id("https://github.com/o/r/pull/2", alert),
                            coletar.row_id("https://github.com/o/r/pull/3", alert))


class AssignReviewersTest(unittest.TestCase):
    def test_keeps_existing_and_assigns_distinct_reviewers(self):
        key = coletar.assign_reviewers(["01", "02"], {"01": {"free": "Reviewer 2", "claude": "Reviewer 1"}})
        self.assertEqual(key["01"], {"free": "Reviewer 2", "claude": "Reviewer 1"})
        self.assertEqual(sorted(key["02"].values()), ["Reviewer 1", "Reviewer 2"])


class MainTest(unittest.TestCase):
    def test_writes_outputs_and_keeps_scores_between_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            prs = tmp / "prs.csv"
            prs.write_text(
                "caso,rodada,stack,repo,numero,url,aberta_em\n"
                "01-x,1,free,MWismeck/hafferi-pr-review-free,2,https://github.com/o/r/pull/2,t\n"
                "01-x,1,claude,MWismeck/hafferi-pr-review-claude,1,https://github.com/o/c/pull/1,t\n",
                encoding="utf-8",
            )
            routes = {
                r"review-free/pulls/2$": SYNTHETIC["pull"],
                r"review-free/pulls/2/comments": SYNTHETIC["review_comments"],
                r"review-free/issues/2/comments": SYNTHETIC["issue_comments"],
                r"review-free/pulls/2/reviews": SYNTHETIC["reviews"],
                r"review-free/commits/.+/check-runs": {"check_runs": SYNTHETIC["check_runs"]},
                r"review-free/code-scanning": SYNTHETIC["code_scanning"],
                **smoke_routes("claude", 1),
                r"review-claude/actions/runs\?head_sha=": {"workflow_runs": [{"id": 11}, {"id": 12}]},
                r"review-claude/logs/11$": CLAUDE_LOG,
                r"review-claude/logs/12$": "cancelled before Claude ran",
            }
            argv = ["--prs", str(prs), "--out", str(tmp / "out"), "--private", str(tmp / "private")]
            self.assertEqual(coletar.main(argv, api=FixtureApi(routes)), 0)

            findings = coletar.read_csv(tmp / "out" / "achados.csv")
            blind_path = tmp / "out" / "para-nota.csv"
            blind = coletar.read_csv(blind_path)
            runs = coletar.read_csv(tmp / "out" / "execucoes.csv")
            key = json.loads((tmp / "private" / "chave-cega.json").read_text(encoding="utf-8"))

            self.assertEqual(len(findings), 4)
            self.assertEqual({row["stack"] for row in findings}, {"free"})
            self.assertEqual({row["revisor_cego"] for row in blind}, {key["01-x"]["free"]})
            self.assertNotIn("stack", blind[0])
            self.assertNotIn("link_comentario", blind[0])
            self.assertTrue(all("github.com" not in row["texto"] for row in blind))
            self.assertEqual(
                [(r["stack"], r["status"], r["minutos"], r["achados"], r["custo_usd"]) for r in runs],
                [("free", "pendente", "", "4", ""), ("claude", "concluida", "1.1", "0", "0.0477")],
            )

            blind[0]["classificacao"] = "pegou"
            blind[0]["utilidade"] = "2"
            with blind_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=coletar.BLIND_FIELDS)
                writer.writeheader()
                writer.writerows(blind)

            self.assertEqual(coletar.main(argv, api=FixtureApi(routes)), 0)
            rerun = {r["row_id"]: r for r in coletar.read_csv(blind_path)}
            self.assertEqual(rerun[blind[0]["row_id"]]["classificacao"], "pegou")
            self.assertEqual(rerun[blind[0]["row_id"]]["utilidade"], "2")
            self.assertEqual(json.loads((tmp / "private" / "chave-cega.json").read_text(encoding="utf-8")), key)
            scored = {r["row_id"]: r for r in coletar.read_csv(tmp / "out" / "achados.csv")}
            self.assertEqual(scored[blind[0]["row_id"]]["classificacao"], "pegou")


if __name__ == "__main__":
    unittest.main()
