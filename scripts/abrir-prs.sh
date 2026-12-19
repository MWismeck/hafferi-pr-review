#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "usage: $0 CASE ROUND [--dry-run]   e.g. $0 13-status-pedidos 1" >&2
  exit 2
}

[[ $# -ge 2 ]] || usage
CASE=$1
ROUND=$2
DRY_RUN=false
[[ ${3:-} == "--dry-run" ]] && DRY_RUN=true
[[ $ROUND =~ ^[0-9]+$ ]] || usage

ROOT=$(git -C "$(dirname "$0")/.." rev-parse --show-toplevel)
OWNER=${OWNER:-$(gh api user --jq .login)}
PATCH="$ROOT/casos/$CASE.patch"
PR_TEXT="$ROOT/casos/$CASE.pr.md"
LEDGER="$ROOT/resultados/prs.csv"
STACKS=(free claude)

[[ -f $PATCH && -f $PR_TEXT ]] || { echo "missing $PATCH or $PR_TEXT" >&2; exit 1; }

TITLE=$(head -n 1 "$PR_TEXT")
BODY=$(tail -n +2 "$PR_TEXT" | sed '/./,$!d')
TYPE=$(sed -E 's/^([a-z]+).*/\1/' <<<"$TITLE")
SLUG=$(sed -E 's/^[a-z]+(\([^)]*\))?: *//' <<<"$TITLE" | tr '[:upper:]' '[:lower:]' |
  sed -E 's/[^a-z0-9]+/-/g; s/^-+|-+$//g' | cut -c1-48 | sed -E 's/-+$//')
BRANCH="$TYPE/$SLUG-r$ROUND"

if [[ -f $LEDGER ]] && grep -q "^$CASE,$ROUND," "$LEDGER"; then
  echo "$CASE round $ROUND is already in $LEDGER" >&2
  exit 1
fi

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

for stack in "${STACKS[@]}"; do
  repo="$OWNER/hafferi-pr-review-$stack"
  dir="$WORK/$stack"
  if git ls-remote --exit-code --heads "https://github.com/$repo.git" "$BRANCH" >/dev/null 2>&1; then
    echo "$repo already has branch $BRANCH" >&2
    exit 1
  fi
  git -c core.autocrlf=false clone --quiet --depth 1 "https://github.com/$repo.git" "$dir"
  git -C "$dir" config core.autocrlf false
  git -C "$dir" switch --quiet -c "$BRANCH"
  git -C "$dir" apply --index "$PATCH"
  git -C "$dir" commit --quiet -m "$TITLE" -m "$BODY"
  echo "$repo: $BRANCH ready ($(git -C "$dir" diff --shortstat HEAD~1 | sed 's/^ //'))"
done

if $DRY_RUN; then
  printf 'title: %s\n\n%s\n' "$TITLE" "$BODY"
  exit 0
fi

for stack in "${STACKS[@]}"; do
  git -C "$WORK/$stack" push --quiet -u origin "$BRANCH"
done

[[ -f $LEDGER ]] || echo "caso,rodada,stack,repo,numero,url,aberta_em" > "$LEDGER"
for stack in "${STACKS[@]}"; do
  repo="$OWNER/hafferi-pr-review-$stack"
  url=$(gh pr create -R "$repo" --base main --head "$BRANCH" --title "$TITLE" --body "$BODY")
  number=${url##*/}
  echo "$CASE,$ROUND,$stack,$repo,$number,$url,$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$LEDGER"
  echo "$url"
done
