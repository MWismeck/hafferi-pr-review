#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "usage: $0 free|claude [--dry-run]" >&2
  exit 2
}

[[ $# -ge 1 ]] || usage
STACK=$1
DRY_RUN=false
[[ ${2:-} == "--dry-run" ]] && DRY_RUN=true
[[ $STACK == free || $STACK == claude ]] || usage

ROOT=$(git -C "$(dirname "$0")/.." rev-parse --show-toplevel)
OWNER=${OWNER:-$(gh api user --jq .login)}
REPO="$OWNER/hafferi-pr-review-$STACK"
README_TEXT="Demo orders service."

destination() {
  local file=$1
  case $file in
    REGRAS.md) [[ $STACK == claude ]] && echo CLAUDE.md || echo REGRAS.md ;;
    stacks/"$STACK"/*) echo "${file#stacks/"$STACK"/}" ;;
    *) echo "$file" ;;
  esac
}

mapfile -t FILES < <(
  git -C "$ROOT" ls-files --cached --others --exclude-standard -- app deploy REGRAS.md "stacks/$STACK" |
    grep -v '/\.gitkeep$' | sort -u
)

if $DRY_RUN; then
  echo "mirror: $REPO"
  for file in "${FILES[@]}"; do echo "$file -> $(destination "$file")"; done
  echo "(generated) -> README.md"
  exit 0
fi

if ! gh repo view "$REPO" >/dev/null 2>&1; then
  gh repo create "$REPO" --public --description "$README_TEXT"
fi

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

if git ls-remote --exit-code --heads "https://github.com/$REPO.git" main >/dev/null 2>&1; then
  gh repo clone "$REPO" "$WORK/mirror" -- --quiet
else
  git init --quiet --initial-branch main "$WORK/mirror"
  git -C "$WORK/mirror" remote add origin "https://github.com/$REPO.git"
fi

find "$WORK/mirror" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +

for file in "${FILES[@]}"; do
  target="$WORK/mirror/$(destination "$file")"
  mkdir -p "$(dirname "$target")"
  cp "$ROOT/$file" "$target"
done
echo "$README_TEXT" > "$WORK/mirror/README.md"

git -C "$WORK/mirror" add -A
if git -C "$WORK/mirror" diff --cached --quiet; then
  echo "$REPO is up to date"
  exit 0
fi
git -C "$WORK/mirror" commit --quiet -m "chore: update service"
git -C "$WORK/mirror" push --quiet origin main
echo "pushed $REPO"
