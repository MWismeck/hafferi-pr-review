"""Score the review stacks from the scored findings and write resultados/PLACAR.md.

Reads:
  resultados/para-nota.csv   scores (id_gabarito, classificacao, severidade_ok, utilidade); --scores
                             reads another scorer's CSV with the same columns, keyed by row_id
  resultados/achados.csv     stack and link of each finding
  resultados/execucoes.csv   minutes per PR
  <private>/gabarito.yaml    planted problems

Recall counts planted problems caught per round. Precision counts findings that are real
(pegou or extra_real) over all scored findings. Noise is falso_positivo plus ruido per PR.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STACKS = ("free", "claude")
COMBINED = "free+claude"
COLUMNS = {"free": "A (free)", "claude": "B (Claude)", COMBINED: "A+B"}
REAL = {"pegou", "extra_real"}
NOISE = {"falso_positivo", "ruido"}
CLASSES = REAL | NOISE


@dataclass(frozen=True)
class Item:
    id: str
    caso: str
    categoria: str
    severidade: str
    quem_deveria_pegar: str


@dataclass(frozen=True)
class Finding:
    row_id: str
    caso: str
    rodada: str
    stack: str
    link: str
    id_gabarito: str
    classificacao: str
    severidade_ok: str
    utilidade: str


@dataclass(frozen=True)
class Run:
    caso: str
    rodada: str
    stack: str
    url: str
    minutos: float | None
    custo_usd: float | None


@dataclass
class Metrics:
    prs: int
    findings: int
    hits: int
    planted: int
    real: int
    noise: int
    recall: float | None
    precision: float | None
    f1: float | None
    noise_per_pr: float | None
    usefulness: float | None
    severity_ok: float | None
    median_minutes: float | None
    cost_per_pr: float | None


def parse_scalar(value: str) -> object:
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        return [parse_scalar(part) for part in value[1:-1].split(",") if part.strip()]
    if value.startswith('"'):
        return json.loads(value)
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1]
    value = value.split(" #")[0].strip()
    try:
        return int(value)
    except ValueError:
        return value


def parse_answer_key(text: str) -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("- "):
            entries.append({})
            line = line[2:]
        if not entries:
            raise ValueError(f"unexpected line before first entry: {raw}")
        key, sep, value = line.strip().partition(":")
        if not sep:
            raise ValueError(f"not a key: value line: {raw}")
        entries[-1][key.strip()] = parse_scalar(value)
    return entries


def load_items(path: Path) -> list[Item]:
    return [
        Item(str(e["id"]), str(e["caso"]), str(e["categoria"]), str(e["severidade"]), str(e["quem_deveria_pegar"]))
        for e in parse_answer_key(path.read_text(encoding="utf-8"))
    ]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def to_float(value: str | None) -> float | None:
    return float(value) if value not in (None, "") else None


def load_findings(results: Path, scores_path: Path) -> list[Finding]:
    sources = read_csv(results / "achados.csv")
    scores = {row["row_id"]: row for row in read_csv(scores_path)}
    unknown = set(scores) - {row["row_id"] for row in sources}
    if unknown:
        raise ValueError(f"{scores_path.name} has rows missing from achados.csv: {', '.join(sorted(unknown))}")
    findings = []
    for source in sources:
        score = scores.get(source["row_id"], {})
        value = lambda name: (score.get(name) or "").strip()
        findings.append(Finding(
            source["row_id"], source["caso"], source["rodada"], source["stack"], source["link_comentario"],
            value("id_gabarito"), value("classificacao"), value("severidade_ok"), value("utilidade"),
        ))
    return findings


def load_runs(results: Path) -> list[Run]:
    return [
        Run(row["caso"], row["rodada"], row["stack"], row["url"], to_float(row.get("minutos")),
            to_float(row.get("custo_usd")))
        for row in read_csv(results / "execucoes.csv")
    ]


def validate(findings: list[Finding], items: list[Item]) -> None:
    case_of = {item.id: item.caso for item in items}
    for finding in findings:
        if finding.classificacao and finding.classificacao not in CLASSES:
            raise ValueError(f"{finding.row_id}: unknown classificacao {finding.classificacao!r}")
        if finding.utilidade and finding.utilidade not in {"0", "1", "2"}:
            raise ValueError(f"{finding.row_id}: utilidade must be 0, 1 or 2")
        if finding.severidade_ok and finding.severidade_ok not in {"sim", "nao"}:
            raise ValueError(f"{finding.row_id}: severidade_ok must be sim or nao")
        if finding.classificacao == "pegou":
            if finding.id_gabarito not in case_of:
                raise ValueError(f"{finding.row_id}: pegou needs a valid id_gabarito, got {finding.id_gabarito!r}")
            if case_of[finding.id_gabarito] != finding.caso:
                raise ValueError(f"{finding.row_id}: {finding.id_gabarito} belongs to {case_of[finding.id_gabarito]}")


def members(stack: str) -> set[str]:
    return set(STACKS) if stack == COMBINED else {stack}


def rounds_of(runs: list[Run]) -> list[str]:
    return sorted({run.rodada for run in runs}, key=int)


def run_pairs(runs: list[Run], stack: str) -> dict[tuple[str, str], list[Run]]:
    pairs: dict[tuple[str, str], list[Run]] = {}
    for run in runs:
        if run.stack in members(stack):
            pairs.setdefault((run.caso, run.rodada), []).append(run)
    wanted = len(members(stack))
    return {key: group for key, group in pairs.items() if len(group) == wanted}


def caught(findings: list[Finding], stack: str, item: Item, rodada: str) -> list[Finding]:
    return [
        f for f in findings
        if f.stack in members(stack) and f.rodada == rodada and f.classificacao == "pegou"
        and f.id_gabarito == item.id
    ]


def ratio(numerator: float, denominator: float) -> float | None:
    return numerator / denominator if denominator else None


def score(items: list[Item], findings: list[Finding], runs: list[Run], stack: str) -> Metrics:
    pairs = run_pairs(runs, stack)
    rounds = sorted({rodada for _, rodada in pairs}, key=int)
    mine = [f for f in findings if f.stack in members(stack) and (f.caso, f.rodada) in pairs]
    scored = [f for f in mine if f.classificacao]
    planted = len(items) * len(rounds)
    hits = sum(1 for item in items for rodada in rounds if caught(findings, stack, item, rodada))
    real = sum(1 for f in scored if f.classificacao in REAL)
    noise = sum(1 for f in scored if f.classificacao in NOISE)
    recall = ratio(hits, planted)
    precision = ratio(real, len(scored))
    f1 = None if recall is None or precision is None else (
        0.0 if recall + precision == 0 else 2 * precision * recall / (precision + recall))
    utilities = [int(f.utilidade) for f in scored if f.utilidade]
    hit_rows = [f for f in scored if f.classificacao == "pegou" and f.severidade_ok]
    minutes = [
        max(run.minutos for run in group) for group in pairs.values()
        if all(run.minutos is not None for run in group)
    ]
    costs = [
        sum(run.custo_usd or 0.0 for run in group) for group in pairs.values()
        if any(run.custo_usd is not None for run in group)
    ]
    return Metrics(
        prs=len(pairs), findings=len(scored), hits=hits, planted=planted, real=real, noise=noise,
        recall=recall, precision=precision, f1=f1, noise_per_pr=ratio(noise, len(pairs)),
        usefulness=statistics.mean(utilities) if utilities else None,
        severity_ok=ratio(sum(1 for f in hit_rows if f.severidade_ok == "sim"), len(hit_rows)),
        median_minutes=statistics.median(minutes) if minutes else None,
        cost_per_pr=statistics.mean(costs) if costs else None,
    )


def category_recall(items: list[Item], findings: list[Finding], runs: list[Run], stack: str) -> dict[str, float | None]:
    rounds = sorted({rodada for _, rodada in run_pairs(runs, stack)}, key=int)
    result = {}
    for categoria in sorted({item.categoria for item in items}):
        group = [item for item in items if item.categoria == categoria]
        hits = sum(1 for item in group for rodada in rounds if caught(findings, stack, item, rodada))
        result[categoria] = ratio(hits, len(group) * len(rounds))
    return result


def consistency(items: list[Item], findings: list[Finding], runs: list[Run], stack: str) -> float | None:
    rounds = sorted({rodada for _, rodada in run_pairs(runs, stack)}, key=int)
    if len(rounds) < 2:
        return None
    outcomes = [[bool(caught(findings, stack, item, rodada)) for rodada in rounds] for item in items]
    ever = sum(1 for row in outcomes if any(row))
    return ratio(sum(1 for row in outcomes if all(row)), ever)


def percent(value: float | None) -> str:
    return "–" if value is None else f"{value * 100:.1f}%"


def number(value: float | None, digits: int = 2) -> str:
    return "–" if value is None else f"{value:.{digits}f}"


def table(header: list[str], rows: list[list[str]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    return lines + ["| " + " | ".join(row) + " |" for row in rows]


def item_cell(findings: list[Finding], runs: list[Run], stack: str, item: Item, rodada: str) -> str:
    hit = caught(findings, stack, item, rodada)
    if hit:
        return f"[yes]({hit[0].link})"
    run = next((r for r in runs if r.stack == stack and r.caso == item.caso and r.rodada == rodada), None)
    return f"[no]({run.url})" if run else "–"


def render(items: list[Item], findings: list[Finding], runs: list[Run]) -> str:
    columns = [*STACKS, COMBINED]
    metrics = {stack: score(items, findings, runs, stack) for stack in columns}
    unscored = sum(1 for f in findings if not f.classificacao)
    rows = [
        ["F1", *[percent(metrics[s].f1) for s in columns]],
        ["Recall (planted problems caught)", *[f"{percent(metrics[s].recall)} ({metrics[s].hits}/{metrics[s].planted})" for s in columns]],
        ["Precision (real findings)", *[f"{percent(metrics[s].precision)} ({metrics[s].real}/{metrics[s].findings})" for s in columns]],
        ["Noise per PR", *[number(metrics[s].noise_per_pr) for s in columns]],
        ["Usefulness (0-2)", *[number(metrics[s].usefulness) for s in columns]],
        ["Severity right when caught", *[percent(metrics[s].severity_ok) for s in columns]],
        ["Median minutes to finish", *[number(metrics[s].median_minutes, 1) for s in columns]],
        ["Consistency between rounds", *[percent(consistency(items, findings, runs, s)) for s in columns]],
    ]
    if any(metrics[s].cost_per_pr is not None for s in columns):
        rows.append(["Cost per PR (USD)", *[number(metrics[s].cost_per_pr, 3) for s in columns]])
    lines = ["# Scoreboard", ""]
    if unscored:
        lines += [f"> {unscored} findings are not scored yet; the numbers below ignore them.", ""]
    lines += table(["Metric", *[COLUMNS[s] for s in columns]], rows)

    categories = {stack: category_recall(items, findings, runs, stack) for stack in columns}
    lines += ["", "## Recall by category", ""]
    lines += table(
        ["Category", *[COLUMNS[s] for s in columns]],
        [[c, *[percent(categories[s][c]) for s in columns]] for c in categories[columns[0]]],
    )

    rounds = rounds_of(runs)
    lines += ["", "## Planted problems", ""]
    header = ["Problem", "Case", "Category", "Severity", *[f"{COLUMNS[s]} r{r}" for s in STACKS for r in rounds]]
    lines += table(header, [
        [item.id, item.caso, item.categoria, item.severidade,
         *[item_cell(findings, runs, s, item, r) for s in STACKS for r in rounds]]
        for item in items
    ])
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=Path, default=ROOT / "resultados")
    parser.add_argument("--answer-key", type=Path, default=ROOT.parent / "arena-privado" / "gabarito.yaml")
    parser.add_argument("--scores", type=Path, help="scores CSV keyed by row_id (default: para-nota.csv)")
    parser.add_argument("--out", type=Path, help="scoreboard path (default: PLACAR.md in --results)")
    args = parser.parse_args(argv)
    scores = args.scores or args.results / "para-nota.csv"

    items = load_items(args.answer_key)
    runs = load_runs(args.results)
    try:
        findings = load_findings(args.results, scores)
        validate(findings, items)
    except ValueError as error:
        print(f"{scores.name}: {error}", file=sys.stderr)
        return 1
    output = args.out or args.results / "PLACAR.md"
    output.write_text(render(items, findings, runs), encoding="utf-8", newline="\n")
    unscored = sum(1 for f in findings if not f.classificacao)
    print(f"{len(items)} planted problems, {len(findings)} findings ({unscored} unscored) -> {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
