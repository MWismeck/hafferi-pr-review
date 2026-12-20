# hafferi-pr-review

Public benchmark that compares two pull request review stacks on the same pull requests:
A (free: CodeAnt, Semgrep, Gitleaks, Trivy, dependency-review) and
B (Claude through claude-code-action with the code-review plugin).

## Layout
- app/: Node 24 + TypeScript + Express + Postgres API (docker compose). Tests with Vitest + supertest.
  Clean architecture: src/domain (entities and errors), src/application (ports and use cases),
  src/infrastructure (Postgres, files), src/http (Express: routes, middleware, schemas).
  Dependencies point inward only: http and infrastructure depend on application, which depends on domain.
- deploy/k8s, deploy/terraform: secure manifests and IaC, the baseline the cases break.
- cases/: per case, NN-name.patch (git diff against main, no commit) and NN-name.pr.md (first line: pull request title and commit message; the rest: description). Each patch applies alone on main.
- stacks/free, stacks/claude: workflows and configuration for each stack.
- scripts/: mirror.sh, open-prs.sh and reveal.sh (bash, Git Bash on Windows and Linux); collect.py, scoreboard.py and build-scoring-prompt.py (Python 3, standard library only + gh CLI). build-scoring-prompt.py writes the blind prompt for independent scorers to docs/, with no hint of which reviewer is which. reveal.sh checks the answer key SHA-256 against the README, requires every finding to be scored and copies the answer key and blind key into results/.
- results/: prs.csv (written by open-prs.sh); findings.csv, runs.csv and to-score.csv (written by collect.py; scores typed into to-score.csv are kept); scorer-N.csv (each independent scorer); consensus.csv (source of every final score); SCOREBOARD.md and SCOREBOARD-scorer-N.md (generated, never edited by hand); answer-key.sealed.yaml (the sealed original, Portuguese, byte-identical), answer-key.yaml (its English translation, used for scoring) and blind-key.json.
- verdict values: caught, real_extra, false_positive, noise. usefulness: 0, 1 or 2. severity_ok: yes or no.
- assets/: images for the README; scoreboard.svg is an animated scoreboard (CSS only, respects prefers-reduced-motion) whose numbers must match results/SCOREBOARD.md.
- RULES.md: review rules, the same for both stacks.
- docs/: local notes on ideas and decisions. Ignored by git, never pushed.

## Rules
- The private answer key lives in ../hafferi-private/ until it is revealed. Never copy it into the repository or the mirrors before reveal.sh.
- answer-key.sealed.yaml is never edited: its SHA-256 is sealed in the README.
- Mirrors receive only app/, deploy/, RULES.md and the stack's folder. Never cases/, scripts/, docs/, results/ or this file.
- Test cases carry no hints: no comment, TODO, variable name or commit message that gives the problem away.
- No real secrets anywhere. Planted secrets are fake, generated on the spot, never in a provider token format.
- Every action is pinned by full commit SHA with the tag in a comment next to it. Check the SHA with gh api before writing it.
- Workflows use pull_request only, never pull_request_target. Minimal permissions per job.
- Files in the repository meant for Claude (this CLAUDE.md, RULES.md) describe the current state and the rules, idempotently: no history, no decision rationale.
- The user makes every commit and push. Never run git commit or git push. Never add Co-Authored-By.
- Before creating a repository, touching a secret or opening a pull request: show the command and wait for the user's OK.
- Code, README, commits and repository files in English (Conventional Commits). Comments in code only when indispensable. Talk to the user in Portuguese.
- Before saying a task is done: npm test, npm run lint and actionlint on the workflows, and show the output.
