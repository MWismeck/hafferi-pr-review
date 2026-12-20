#!/usr/bin/env bash
set -euo pipefail

ROOT=$(git -C "$(dirname "$0")/.." rev-parse --show-toplevel)
PRIVATE=${PRIVATE:-$ROOT/../arena-privado}
RESULTS=$ROOT/resultados
KEY=$PRIVATE/gabarito.yaml

sealed=$(grep -oE '^[0-9a-f]{64}$' "$ROOT/README.md" | head -n 1)
actual=$(sha256sum "$KEY" | cut -d' ' -f1)
if [[ -z $sealed || $sealed != "$actual" ]]; then
  echo "answer key hash $actual does not match the sealed hash ${sealed:-<none>} in README.md" >&2
  exit 1
fi

output=$(python -I "$ROOT/scripts/placar.py" --results "$RESULTS" --answer-key "$KEY")
echo "$output"
if grep -q "not scored" "$RESULTS/PLACAR.md"; then
  echo "score every finding in resultados/para-nota.csv before revealing" >&2
  exit 1
fi

cp "$KEY" "$RESULTS/gabarito.yaml"
cp "$PRIVATE/chave-cega.json" "$RESULTS/chave-cega.json"
(cd "$RESULTS" && echo "$sealed  gabarito.yaml" | sha256sum --check)
echo "revealed into $RESULTS"
