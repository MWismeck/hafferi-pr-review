#!/usr/bin/env bash
set -euo pipefail

ROOT=$(git -C "$(dirname "$0")/.." rev-parse --show-toplevel)
PRIVATE=${PRIVATE:-$ROOT/../hafferi-private}
RESULTS=$ROOT/results
SEALED=$PRIVATE/answer-key.sealed.yaml
KEY=$PRIVATE/answer-key.yaml

sealed=$(grep -oE '^[0-9a-f]{64}$' "$ROOT/README.md" | head -n 1)
actual=$(sha256sum "$SEALED" | cut -d' ' -f1)
if [[ -z $sealed || $sealed != "$actual" ]]; then
  echo "answer key hash $actual does not match the sealed hash ${sealed:-<none>} in README.md" >&2
  exit 1
fi

output=$(python -I "$ROOT/scripts/scoreboard.py" --results "$RESULTS" --answer-key "$KEY")
echo "$output"
if grep -q "not scored" "$RESULTS/SCOREBOARD.md"; then
  echo "score every finding in results/to-score.csv before revealing" >&2
  exit 1
fi

cp "$SEALED" "$RESULTS/answer-key.sealed.yaml"
cp "$KEY" "$RESULTS/answer-key.yaml"
cp "$PRIVATE/blind-key.json" "$RESULTS/blind-key.json"
(cd "$RESULTS" && echo "$sealed  answer-key.sealed.yaml" | sha256sum --check)
echo "revealed into $RESULTS"
