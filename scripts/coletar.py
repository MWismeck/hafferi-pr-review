"""Collect review output from the mirror PRs listed in resultados/prs.csv.

Writes:
  resultados/achados.csv     one row per finding, with stack and links
  resultados/execucoes.csv   one row per PR: minutes until the stack finished, finding count and
                             cost reported by the Claude run (total_cost_usd in its log)
  resultados/para-nota.csv   blind copy for scoring: no stack, bot names or links
  <private>/chave-cega.json  which stack is "Reviewer 1" or "Reviewer 2" in each case

Scores typed into para-nota.csv are kept when the script runs again.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import re
import secrets
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Protocol

ROOT = Path(__file__).resolve().parent.parent
SCORE_FIELDS = ["id_gabarito", "classificacao", "severidade_ok", "utilidade"]
FINDING_FIELDS = [
    "row_id", "caso", "rodada", "stack", "revisor_cego", "fonte", "tipo", "arquivo", "linha",
    "texto", *SCORE_FIELDS, "minutos", "custo_usd", "link_comentario",
]
BLIND_FIELDS = ["row_id", "caso", "rodada", "revisor_cego", "arquivo", "linha", "texto", *SCORE_FIELDS]
RUN_FIELDS = ["caso", "rodada", "stack", "url", "status", "minutos", "achados", "custo_usd"]
COSTED_STACKS = {"claude"}
COST_PATTERN = re.compile(r'"total_cost_usd":\s*([0-9.eE+-]+)')
REVIEWERS = ("Reviewer 1", "Reviewer 2")

META_COMMENTS = [
    ("codeant-ai[bot]", "CodeAnt Review Status"),
    ("codeant-ai[bot]", "CodeAnt-AI Description"),
    ("codeant-ai[bot]", "CodeAnt PR Risk"),
    ("github-advanced-security[bot]", "Code Scanning has recently been set up"),
    ("github-actions[bot]", "No vulnerabilities or license issues"),
    ("claude[bot]", "No issues found"),
]
ALERT_MIRRORS = {"github-advanced-security[bot]"}
RULES_FILES = re.compile(r"\b(?:CLAUDE|REGRAS)\.md\b", re.IGNORECASE)
TOOL_NAMES = re.compile(
    r"code\s*ant(?:[\s-]*ai)?|semgrep|gitleaks|trivy|claude|anthropic|dependency[\s-]review"
    r"|github advanced security|codeql",
    re.IGNORECASE,
)


class Api(Protocol):
    def get(self, path: str) -> Any: ...
    def get_all(self, path: str) -> list[Any]: ...
    def run_log(self, repo: str, run_id: int) -> str: ...


class GhApi:
    def _run(self, *args: str) -> Any:
        result = subprocess.run(["gh", "api", *args], capture_output=True, text=True, encoding="utf-8")
        if result.returncode != 0:
            raise RuntimeError(f"gh api {' '.join(args)} failed: {result.stderr.strip()}")
        return json.loads(result.stdout)

    def get(self, path: str) -> Any:
        return self._run(path)

    def get_all(self, path: str) -> list[Any]:
        pages = self._run("--paginate", "--slurp", path)
        return [item for page in pages for item in page]

    def run_log(self, repo: str, run_id: int) -> str:
        result = subprocess.run(
            ["gh", "run", "view", str(run_id), "-R", repo, "--log"], capture_output=True, text=True, encoding="utf-8",
        )
        if result.returncode != 0:
            raise RuntimeError(f"gh run view {run_id} failed: {result.stderr.strip()}")
        return result.stdout


@dataclass
class PullRequest:
    caso: str
    rodada: str
    stack: str
    repo: str
    numero: str
    url: str


@dataclass
class Finding:
    fonte: str
    tipo: str
    arquivo: str
    linha: str
    texto: str
    link: str
    created_at: str


@dataclass
class PrResult:
    pr: PullRequest
    findings: list[Finding] = field(default_factory=list)
    minutes: float | None = None
    finished: bool = False
    cost: float | None = None


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def is_meta(login: str, body: str) -> bool:
    return any(login == bot and marker in body for bot, marker in META_COMMENTS)


def fetch_raw(api: Api, pr: PullRequest) -> dict[str, Any]:
    base = f"repos/{pr.repo}"
    pull = api.get(f"{base}/pulls/{pr.numero}")
    try:
        alerts = api.get_all(f"{base}/code-scanning/alerts?ref=refs/pull/{pr.numero}/merge&per_page=100")
    except RuntimeError:
        alerts = []
    return {
        "pull": pull,
        "review_comments": api.get_all(f"{base}/pulls/{pr.numero}/comments?per_page=100"),
        "issue_comments": api.get_all(f"{base}/issues/{pr.numero}/comments?per_page=100"),
        "reviews": api.get_all(f"{base}/pulls/{pr.numero}/reviews?per_page=100"),
        "check_runs": api.get(f"{base}/commits/{pull['head']['sha']}/check-runs?per_page=100")["check_runs"],
        "code_scanning": alerts,
    }


def extract_findings(raw: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []
    for comment in raw["review_comments"]:
        if comment["user"]["login"] in ALERT_MIRRORS:
            continue
        findings.append(Finding(
            fonte=comment["user"]["login"], tipo="inline", arquivo=comment.get("path") or "",
            linha=str(comment.get("line") or comment.get("original_line") or ""),
            texto=comment["body"], link=comment["html_url"], created_at=comment["created_at"],
        ))
    for comment in raw["issue_comments"]:
        login = comment["user"]["login"]
        if comment["user"].get("type") != "Bot" or is_meta(login, comment["body"]):
            continue
        findings.append(Finding(
            fonte=login, tipo="comment", arquivo="", linha="", texto=comment["body"],
            link=comment["html_url"], created_at=comment["created_at"],
        ))
    for review in raw["reviews"]:
        login = review["user"]["login"]
        if not review.get("body") or review["user"].get("type") != "Bot" or is_meta(login, review["body"]):
            continue
        findings.append(Finding(
            fonte=login, tipo="review", arquivo="", linha="", texto=review["body"],
            link=review["html_url"], created_at=review.get("submitted_at") or "",
        ))
    for alert in raw["code_scanning"]:
        if alert.get("state") != "open":
            continue
        instance = alert.get("most_recent_instance") or {}
        location = instance.get("location") or {}
        rule = alert.get("rule") or {}
        message = (instance.get("message") or {}).get("text", "")
        findings.append(Finding(
            fonte=f"code-scanning:{alert['tool']['name']}", tipo="alert",
            arquivo=location.get("path", ""), linha=str(location.get("start_line") or ""),
            texto=f"[{rule.get('severity', '')}] {rule.get('id', '')}: {rule.get('description', '')}\n{message}".strip(),
            link=alert["html_url"], created_at=alert["created_at"],
        ))
    return findings


def minutes_to_finish(raw: dict[str, Any]) -> float | None:
    opened = parse_time(raw["pull"]["created_at"])
    ends = [parse_time(run["completed_at"]) for run in raw["check_runs"] if run.get("completed_at")]
    bot_comments = [
        comment for comment in raw["issue_comments"] + raw["review_comments"]
        if comment["user"].get("type") == "Bot"
    ]
    ends += [parse_time(comment.get("updated_at") or comment["created_at"]) for comment in bot_comments]
    if not ends:
        return None
    return round((max(ends) - opened).total_seconds() / 60, 1)


def is_finished(raw: dict[str, Any]) -> bool:
    runs = raw["check_runs"]
    return bool(runs) and all(run.get("completed_at") for run in runs)


def cost_from_log(log: str) -> float | None:
    values = [float(value) for value in COST_PATTERN.findall(log)]
    return round(sum(values), 4) if values else None


def run_cost(api: Api, pr: PullRequest, head_sha: str) -> float | None:
    runs = api.get(f"repos/{pr.repo}/actions/runs?head_sha={head_sha}&event=pull_request&per_page=100")
    costs = [cost_from_log(api.run_log(pr.repo, run["id"])) for run in runs["workflow_runs"]]
    known = [cost for cost in costs if cost is not None]
    return round(sum(known), 4) if known else None


def collect(api: Api, prs: list[PullRequest]) -> list[PrResult]:
    results = []
    for pr in prs:
        raw = fetch_raw(api, pr)
        finished = is_finished(raw)
        cost = run_cost(api, pr, raw["pull"]["head"]["sha"]) if finished and pr.stack in COSTED_STACKS else None
        results.append(PrResult(
            pr=pr, findings=extract_findings(raw), minutes=minutes_to_finish(raw), finished=finished, cost=cost,
        ))
    return results


def blind_text(text: str) -> str:
    text = re.sub(r"<details>.*?</details>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<a [^>]*>\s*(?:👍|👎)\s*</a>\s*\|?", "", text)
    text = re.sub(r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)", "", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+", "[link]", text)
    text = RULES_FILES.sub("[rules]", html.unescape(text))
    text = TOOL_NAMES.sub("[tool]", text)
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n", text).strip()


def row_id(pr_url: str, link: str) -> str:
    return hashlib.sha1(f"{pr_url}|{link}".encode()).hexdigest()[:10]


def assign_reviewers(cases: list[str], key: dict[str, dict[str, str]]) -> dict[str, dict[str, str]]:
    for case in cases:
        if case not in key:
            first, second = REVIEWERS if secrets.randbelow(2) == 0 else REVIEWERS[::-1]
            key[case] = {"free": first, "claude": second}
    return key


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, fields: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def build_rows(
    results: list[PrResult], key: dict[str, dict[str, str]], scores: dict[str, dict[str, str]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    findings, blind, runs = [], [], []
    for result in results:
        pr = result.pr
        reviewer = key[pr.caso][pr.stack]
        minutes = "" if result.minutes is None or not result.finished else result.minutes
        cost = "" if result.cost is None else result.cost
        runs.append({"caso": pr.caso, "rodada": pr.rodada, "stack": pr.stack, "url": pr.url,
                     "status": "concluida" if result.finished else "pendente",
                     "minutos": minutes, "achados": len(result.findings), "custo_usd": cost})
        for finding in result.findings:
            rid = row_id(pr.url, finding.link)
            score = {name: scores.get(rid, {}).get(name, "") for name in SCORE_FIELDS}
            common = {"row_id": rid, "caso": pr.caso, "rodada": pr.rodada, "revisor_cego": reviewer,
                      "arquivo": finding.arquivo, "linha": finding.linha, **score}
            findings.append({**common, "stack": pr.stack, "fonte": finding.fonte, "tipo": finding.tipo,
                             "texto": finding.texto, "minutos": minutes, "custo_usd": cost,
                             "link_comentario": finding.link})
            blind.append({**common, "texto": blind_text(finding.texto)})
    order = lambda row: (row["caso"], int(row["rodada"]), row.get("revisor_cego", ""), row["arquivo"], row["linha"])
    return sorted(findings, key=order), sorted(blind, key=order), runs


def load_prs(path: Path) -> list[PullRequest]:
    return [
        PullRequest(row["caso"], row["rodada"], row["stack"], row["repo"], row["numero"], row["url"])
        for row in read_csv(path)
    ]


def main(argv: list[str] | None = None, api: Api | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--prs", type=Path, default=ROOT / "resultados" / "prs.csv")
    parser.add_argument("--out", type=Path, default=ROOT / "resultados")
    parser.add_argument("--private", type=Path, default=ROOT.parent / "arena-privado")
    args = parser.parse_args(argv)

    prs = load_prs(args.prs)
    if not prs:
        print(f"no PRs in {args.prs}", file=sys.stderr)
        return 1

    key_path = args.private / "chave-cega.json"
    key = json.loads(key_path.read_text(encoding="utf-8")) if key_path.exists() else {}
    key = assign_reviewers(sorted({pr.caso for pr in prs}), key)
    args.private.mkdir(parents=True, exist_ok=True)
    key_path.write_text(json.dumps(key, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    scores = {row["row_id"]: row for row in read_csv(args.out / "para-nota.csv")}
    results = collect(api or GhApi(), prs)
    findings, blind, runs = build_rows(results, key, scores)
    write_csv(args.out / "achados.csv", FINDING_FIELDS, findings)
    write_csv(args.out / "para-nota.csv", BLIND_FIELDS, blind)
    write_csv(args.out / "execucoes.csv", RUN_FIELDS, runs)
    print(f"{len(prs)} PRs, {len(findings)} findings -> {args.out}")
    pending = [result.pr.url for result in results if not result.finished]
    if pending:
        print("still running, collect again later:\n  " + "\n  ".join(pending), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
