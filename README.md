<div align="center">

# 🐦‍⬛ hafferi · pr review

**Same pull requests, issues only I know about, two isolated review stacks.**<br>
A free stack against Claude, scored in public.

![rounds](https://img.shields.io/badge/rounds-2-informational)
![pull requests](https://img.shields.io/badge/pull%20requests-56-informational)
![findings](https://img.shields.io/badge/findings-147-informational)
![answer key](https://img.shields.io/badge/answer%20key-sealed%20SHA--256-success)
![scoring](https://img.shields.io/badge/scoring-blind%20%2B%202%20independent%20scorers-success)

<sub>*Hafferi* comes from *Cyanocorax hafferi*, a Brazilian corvid described in 2013.</sub>

[Stacks](#stacks) · [Method](#method) · [Metrics](#metrics) · [Answer key](#answer-key) · [Scoreboard](#scoreboard) · [Limitations](#limitations) · [Reproducing](#reproducing)

</div>

<p align="center">
  <img src="assets/scoreboard.svg" width="100%" alt="Animated scoreboard: F1 55.0% for the free stack and 95.7% for Claude; recall 100% and 91.7%; precision 37.9% and 100%; consistency 100% and 83.3%; noise per PR 2.57 and 0.00">
</p>

> [!IMPORTANT]
> By the decision rule (highest F1), **stack B wins: 95.7% against 55.0%**. Run both if missing a planted problem costs more than reading noise: **A+B caught everything**.

---

<a id="stacks"></a>

## 🧰 The stacks

| | 🟢 Stack A: free | 🟣 Stack B: Claude |
| --- | --- | --- |
| **AI PR review** | CodeAnt (free tier) | `claude-code-action` + `code-review` plugin |
| **SAST** | Semgrep | Claude |
| **Secrets** | Gitleaks | Claude |
| **Dependencies** | Dependabot alerts + `dependency-review-action` | Claude |
| **IaC and images** | Trivy (config + fs) | Claude |

<a id="method"></a>

## 🔬 Method

```mermaid
flowchart LR
    C[14 cases<br/>planted issues] --> A[Mirror A<br/>free stack]
    C --> B[Mirror B<br/>Claude]
    A --> P[Pull requests<br/>2 rounds]
    B --> P
    P --> F[Findings<br/>collected]
    F --> S[Blind scoring<br/>2 independent scorers]
    S --> K[Consensus<br/>author breaks ties]
    K --> R[Scoreboard]
    H[(Sealed<br/>answer key)] -.->|revealed after scoring| R
```

| | Principle | How |
| --- | --- | --- |
| 🪞 | **Isolated mirrors** | Each stack runs in its own mirror repository with the same code and the same pull requests, so neither reviewer reads the other. |
| 📏 | **Same rules** | [`RULES.md`](RULES.md) defines what blocks a merge. Both stacks get it. |
| 🔒 | **Sealed answer key** | Each planted issue is listed in a private answer key. Its SHA-256 is published here before the first round, and the file is published after scoring. |
| 🙈 | **No hints** | No comments, names or commit messages point at a planted issue. Planted secrets are fake and generated on the spot. |
| 🔁 | **Two rounds per case** | Every case runs twice per stack on a fresh pull request; the scoreboard reports the mean and the consistency. |
| 🎭 | **Blind scoring** | Reviewer names are replaced by "Reviewer 1" and "Reviewer 2", shuffled per case, before scoring and revealed afterwards. |
| ⚖️ | **Independent scorers** | Two independent scorers grade every finding from the same blind prompt (rules, pull requests, answer key and findings, with no tool names). The author only breaks ties where they disagree; agreement is reported as Cohen's kappa. |

### Test cases

14 pull requests of 50 to 200 lines each: code vulnerabilities, leaked secrets, logic bugs, Kubernetes and Terraform misconfigurations, vulnerable dependencies, and two clean controls to measure false positives.

<a id="metrics"></a>

## 📐 Metrics

Columns: **A**, **B** and **A+B** (the union of both).

| Metric | Definition |
| --- | --- |
| **Recall** | Planted issues caught, per round. An issue counts as caught when at least one finding in its pull request points at it. |
| **Precision** | Findings that are real (a planted issue or another genuine problem) over all findings. |
| **F1** | Harmonic mean of recall and precision. |
| **Noise per PR** | False positives plus noise (style, generic advice, duplicates) per pull request, controls included. |
| **Usefulness** | 0 (useless) to 2 (actionable as written), averaged over findings. |
| **Severity** | Share of caught issues reported with the right severity. |
| **Time** | Median minutes from opening the pull request until every check and bot comment finished. |
| **Consistency** | Issues caught in every round over issues caught in any round. |
| **Cost** | API-equivalent cost reported by the Claude run; the free stack has no measured cost. |

> [!TIP]
> **Decision rule.** The stack with the highest F1 on security and logic cases wins; a tie goes to the stack with less noise.

<a id="answer-key"></a>

## 🔑 Answer key

SHA-256 of the answer key, sealed on 2026-12-19:

```
582a00fb46ffe710835cbce51f9444057e32d3e09231c6d98785cb0857d82631
```

It was published after round 1 was scored, together with the cases and the blind key, so anyone can check it:

```bash
sha256sum results/answer-key.sealed.yaml
```

> [!NOTE]
> The sealed file is the original, written in Portuguese, and stays byte-identical so the hash keeps matching. [`answer-key.yaml`](results/answer-key.yaml) is its English translation, with the case names used in this repository; the scoreboard reads the translation.
>
> Round 2 runs after this publication. Neither stack is pointed at it: each stack reviews its own mirror, which receives only `app/`, `deploy/`, the review rules and that stack's workflow, never `cases/`, `results/` or this README.

<a id="scoreboard"></a>

## 🏆 Scoreboard

Two rounds, 14 pull requests per stack per round (56 pull requests, 147 findings). Full table, per-problem links and per-category recall in [`results/SCOREBOARD.md`](results/SCOREBOARD.md).

| Metric | 🟢 A (free) | 🟣 B (Claude) | A+B |
| --- | --- | --- | --- |
| **F1** | 55.0% <sub>(53.2-60.3% by scorer)</sub> | **95.7%** 🏆 | 67.6% |
| **Recall** | **100%** <sub>(24/24)</sub> | 91.7% <sub>(22/24)</sub> | 100% <sub>(24/24)</sub> |
| **Precision** | 37.9% <sub>(44/116)</sub> | **100%** <sub>(31/31)</sub> | 51.0% <sub>(75/147)</sub> |
| **Noise per PR** | 2.57 | **0.00** | 2.57 |
| **Usefulness (0-2)** | 1.28 <sub>(0.88 by the stricter scorer)</sub> | **2.00** | 1.44 |
| **Severity right when caught** | 94.7% | 96.8% | 95.7% |
| **Consistency between rounds** | **100%** | 83.3% | 100% |
| **Median minutes to finish** | 1.6 | 0.8 | 1.6 |
| **Cost per PR** | – | $0.071 <sub>(API-equivalent)</sub> | – |

- ✅ Both controls came back clean on both stacks in both rounds.
- 🟢 Stack A caught every planted problem in both rounds. Most of its noise is low-severity scanner output and several comments on the same defect.
- 🟣 Stack B missed one planted problem per round, each time leaving no comment on the pull request: the committed private key in round 1 and the path traversal in round 2. Every finding it posted was real.
- 🏁 By the decision rule (highest F1), stack B wins. Run both if missing a planted problem costs more than reading noise: A+B caught everything.
- ⚖️ Scores: two independent scorers ([`scorer-1.csv`](results/scorer-1.csv), [`scorer-2.csv`](results/scorer-2.csv)) agreed on 113 of 147 classifications (Cohen's kappa 0.69 in round 1, 0.51 in round 2). Every classification disagreement was on a stack A finding. In round 2, a finding that is the same code scanning alert as a round 1 finding took the round 1 consensus score; the author broke the remaining ties. [`consensus.csv`](results/consensus.csv) records the source of every final score.

<a id="limitations"></a>

## ⚠️ Limitations

| Limitation | Detail |
| --- | --- |
| **Small sample** | 12 planted issues and 2 controls in one TypeScript service. Treat the numbers as a signal, not a ranking. |
| **One author** | The same person wrote the cases and broke ties between the scorers. Blind scoring reduces the bias but does not remove it: comment format (raw scanner output, an AI agent prompt block) can still give a reviewer away. |
| **Split findings** | Precision counts comments, so a reviewer that splits one planted problem into several accurate comments scores more real findings than one that writes a single complete comment. Recall counts problems, not comments. |
| **Usefulness is the least reliable score** | Scorers disagreed on how useful a duplicate is; the scoreboard notes the range. |
| **Answer key wording** | G10 lists a missing KMS key and missing logging and versioning next to the public policy; the bucket still has default SSE-S3 encryption. The key is sealed, so the wording stays and scorers judge those findings on their own. |
| **Default setups** | Each tool runs with its documented default or official example configuration. Tuned rules or prompts could change the result. |
| **Scope of stack A** | Trivy scans the repository (config and filesystem), not built images, so a vulnerable base image is only expected from the AI reviewers. |
| **Cost** | Stack B runs with a Claude subscription token; the cost shown is the API-equivalent estimate from Claude Code, not a bill. CodeAnt's free tier allows 50 AI reviews per month. |
| **Snapshot** | Tool versions and models as of December 2026. |

<a id="reproducing"></a>

## 🔄 Reproducing

```bash
scripts/mirror.sh free && scripts/mirror.sh claude   # sync the mirrors
scripts/open-prs.sh 01-order-search 1                 # open one case, round 1, in both mirrors
python -I scripts/collect.py                          # collect findings, minutes and cost
python -I scripts/build-scoring-prompt.py             # blind prompt for the independent scorers
python -I scripts/scoreboard.py                       # score results/to-score.csv
scripts/reveal.sh                                     # check the sealed hash and publish the answer key
```

## 🗂️ Repository layout

```text
.
├── app/                 orders API (Node 24, TypeScript, Express, Postgres)
├── deploy/
│   ├── k8s/             the secure baseline the cases modify
│   └── terraform/
├── cases/               one patch per test case, published with the answer key
├── stacks/
│   ├── free/            workflows and configuration for each stack
│   └── claude/
├── scripts/             mirroring, PR automation, collection and scoring
└── results/             findings, scores, answer key and the generated scoreboard, published after scoring
```

## ▶️ Running the app

```bash
cd app
cp .env.example .env   # fill in POSTGRES_PASSWORD and AUTH_TOKENS (token:role,token:role)
docker compose up -d --build --wait
npm ci
npm test
DATABASE_URL=postgres://orders:<password>@localhost:5432/orders npm run test:integration
```
