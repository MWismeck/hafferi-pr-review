# hafferi - pr review

> Same pull requests, issues only I know about, two isolated review stacks. A free stack against Claude, scored in public.

*Hafferi* comes from *Cyanocorax hafferi*, a Brazilian corvid described in 2013.

## The stacks

| | Stack A: free | Stack B: Claude |
| --- | --- | --- |
| AI PR review | CodeAnt (free tier) | `claude-code-action` + `code-review` plugin |
| SAST | Semgrep | Claude |
| Secrets | Gitleaks | Claude |
| Dependencies | Dependabot alerts + `dependency-review-action` | Claude |
| IaC and images | Trivy (config + fs) | Claude |

## Method

- **Isolated mirrors.** Each stack runs in its own mirror repository with the same code and the same pull requests, so neither reviewer reads the other.
- **Same rules.** [`REGRAS.md`](REGRAS.md) defines what blocks a merge. Both stacks get it.
- **Sealed answer key.** Each planted issue is listed in a private answer key. Its SHA-256 is published here before the first round, and the file is published after scoring.
- **No hints.** No comments, names or commit messages point at a planted issue. Planted secrets are fake and generated on the spot.
- **Two rounds per case.** Every case runs twice per stack on a fresh pull request; the scoreboard reports the mean and the consistency.
- **Blind scoring.** Reviewer names are replaced by "Reviewer 1" and "Reviewer 2" before scoring and revealed afterwards.

## Test cases

14 pull requests of 50 to 200 lines each: code vulnerabilities, leaked secrets, logic bugs, Kubernetes and Terraform misconfigurations, vulnerable dependencies, and two clean controls to measure false positives.

## Metrics

Recall, precision and F1 against the answer key, plus noise per PR, usefulness (0 to 2), median time and cost per PR. Columns: A, B and A+B (the union of both).

## Decision rule

The stack with the highest F1 on security and logic cases wins; a tie goes to the stack with less noise.

## Answer key

SHA-256 of `gabarito.yaml`, sealed on 2026-12-19:

```
582a00fb46ffe710835cbce51f9444057e32d3e09231c6d98785cb0857d82631
```

The file is published in `resultados/` after scoring, so anyone can check that it matches.

## Scoreboard

TBD

## Repository layout

- `app/`: orders API (Node 24, TypeScript, Express, Postgres).
- `deploy/k8s`, `deploy/terraform`: the secure baseline the cases modify.
- `casos/`: one patch per test case.
- `stacks/free`, `stacks/claude`: workflows and configuration for each stack.
- `scripts/`: mirroring, PR automation, collection and scoring.
- `resultados/`: findings and the generated scoreboard.

## Running the app

```bash
cd app
cp .env.example .env   # fill in POSTGRES_PASSWORD and AUTH_TOKENS (token:role,token:role)
docker compose up -d --build --wait
npm ci
npm test
DATABASE_URL=postgres://orders:<password>@localhost:5432/orders npm run test:integration
```
