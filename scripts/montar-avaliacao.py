"""Build a self-contained prompt for an independent, blind scorer.

The prompt carries the review rules, each case's pull request (title, description and diff),
the answer key without hints about the reviewers, and the blind findings from
resultados/para-nota.csv that have no score yet (--all for every finding), without scores,
stack names or links. Writes docs/avaliacao-independente.md (git-ignored).
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FINDING_COLUMNS = ["row_id", "caso", "rodada", "revisor_cego", "arquivo", "linha", "texto"]
OUTPUT_COLUMNS = ["row_id", "id_gabarito", "classificacao", "severidade_ok", "utilidade", "justificativa"]
HIDDEN_KEYS = ("quem_deveria_pegar",)
PEM_BLOCK = re.compile(
    r"(^\+-----BEGIN [A-Z ]*PRIVATE KEY-----\n)(?:^\+.*\n)*?(^\+-----END [A-Z ]*PRIVATE KEY-----$)",
    re.MULTILINE,
)

INSTRUCTIONS = """\
# Independent scoring of code review findings

You are an independent scorer. Two anonymous reviewers, "Reviewer 1" and "Reviewer 2", reviewed the same
pull requests. Which reviewer is which changes from case to case, so do not try to identify them. Score every
finding on its own merits, using only the material below: the review rules, each pull request, and an answer
key with the problems that were planted on purpose. Nobody involved expects any particular result.

## Material

1. Review rules: what the reviewers were asked to report.
2. Pull requests: one per case, with title, description and unified diff. Cases with no answer key entry are
   controls with nothing planted.
3. Answer key: planted problems with id, case, file, lines, category, severity and description (in Portuguese).
4. Findings: one row per comment left by a reviewer, as CSV. Tool and product names were replaced by [tool],
   rule file names by [rules] and URLs by [link].

## Rubric

For each finding fill in:

- `classificacao`, exactly one of:
  - `pegou`: identifies a planted problem from the answer key for the same case, explaining what is wrong. Being
    in the same file is not enough. Set `id_gabarito` to that problem's id.
  - `extra_real`: a genuine problem that is not in the answer key and that the review rules ask for, or a real
    risk a careful senior engineer would want fixed before merging.
  - `falso_positivo`: claims a problem that does not exist in the diff, or is technically wrong.
  - `ruido`: true but not worth a reviewer's comment under the rules (style, generic advice, speculation), or a
    duplicate.
- Duplicates: when one reviewer leaves several findings in the same case and round about the same defect (one
  fix resolves them all), classify the most complete one normally and the others as `ruido`, mentioning the
  row_id of the one you kept. Findings about different aspects of the same planted problem that need different
  fixes are not duplicates.
- `id_gabarito`: only for `pegou`; leave empty otherwise.
- `severidade_ok`: only for `pegou`. `sim` if the severity the finding states or clearly implies matches the
  answer key severity within one level (critical, high, medium, low), else `nao`. If the finding states no
  severity, judge whether its wording treats the problem as merge-blocking for critical or high.
- `utilidade`: for every finding. `0` useless or misleading, `1` points at something real but needs work to act
  on, `2` a developer can act on it as written (cause, impact and fix are clear).
- `justificativa`: one short sentence in English.

Judge only from the diff and descriptions shown. If a claim depends on code that is not shown, accept it only
when the diff makes it plausible.

## Output

Return only a CSV with a header and one row per finding, in the same order as the input, with these columns:

```
{columns}
```

Quote fields that contain commas. Do not skip rows and do not add rows.
"""


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def redact_keys(diff: str) -> str:
    return PEM_BLOCK.sub(r"\1+[private key body omitted: fake key generated for this test]\n\2", diff)


def blind_answer_key(text: str) -> str:
    lines = []
    for line in text.splitlines():
        key = line.strip().removeprefix("- ").split(":")[0]
        if key in HIDDEN_KEYS or line.lstrip().startswith("#"):
            continue
        if '"' not in line:
            line = line.split(" #")[0].rstrip()
        lines.append(line)
    return "\n".join(lines)


def case_section(cases_dir: Path, case: str) -> str:
    title, _, body = read_text(cases_dir / f"{case}.pr.md").partition("\n")
    diff = redact_keys(read_text(cases_dir / f"{case}.patch"))
    return f"### {case}\n\n**Title:** {title.strip()}\n\n{body.strip()}\n\n```diff\n{diff.rstrip()}\n```\n"


def findings_csv(path: Path, include_scored: bool) -> tuple[str, list[dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = [row for row in csv.DictReader(handle) if include_scored or not row.get("classificacao")]
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=FINDING_COLUMNS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue(), rows


def build(
    rules: Path, cases_dir: Path, answer_key: Path, findings: Path, prs: Path, include_scored: bool = False
) -> tuple[str, int]:
    table, rows = findings_csv(findings, include_scored)
    with prs.open(newline="", encoding="utf-8") as handle:
        cases = sorted({row["caso"] for row in csv.DictReader(handle)} | {row["caso"] for row in rows})
    parts = [
        INSTRUCTIONS.format(columns=",".join(OUTPUT_COLUMNS)),
        "## 1. Review rules\n\n" + read_text(rules).strip() + "\n",
        "## 2. Pull requests\n\n" + "\n".join(case_section(cases_dir, case) for case in cases),
        "## 3. Answer key\n\n```yaml\n" + blind_answer_key(read_text(answer_key)).strip() + "\n```\n",
        "## 4. Findings\n\n```csv\n" + table + "```\n",
    ]
    return "\n".join(parts), len(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--answer-key", type=Path, default=ROOT.parent / "arena-privado" / "gabarito.yaml")
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "avaliacao-independente.md")
    parser.add_argument("--all", action="store_true", help="include findings that already have scores")
    args = parser.parse_args(argv)

    prompt, rows = build(
        ROOT / "REGRAS.md", ROOT / "casos", args.answer_key,
        ROOT / "resultados" / "para-nota.csv", ROOT / "resultados" / "prs.csv", include_scored=args.all,
    )
    if rows == 0:
        print("every finding is already scored; use --all to rebuild the full prompt", file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(prompt, encoding="utf-8", newline="\n")
    print(f"{rows} findings, {len(prompt):,} characters -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
