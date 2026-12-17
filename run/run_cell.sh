#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 3 ]]; then
  echo "usage: $0 <freehand|codex> <model> <instance_id>" >&2
  exit 2
fi
harness=$1 model=$2 instance=$3
[[ $harness == freehand || $harness == codex ]] || exit 2
[[ $model == gpt-6.2-astra || $model == gpt-6.2-sol ]] || exit 2
rg -qx "$instance" slice.txt || { echo "Instance not pinned: $instance" >&2; exit 2; }
suffix=${instance//__/_1776_}
out="$PWD/out/$harness-$model/$instance"
if [[ -e $out/run.json ]]; then
  echo "Run already recorded at $out; archive it before an intentional rerun" >&2
  exit 2
fi
mkdir -p "$out/home"
chmod 700 "$out/home"
if [[ $harness == freehand ]]; then
  auth="$PWD/.private/freehand-home/auth.json"
  [[ -f $auth ]] || { echo "Freehand ChatGPT sign-in missing: run FREEHAND_HOME=.private/freehand-home freehand login" >&2; exit 2; }
  cp "$auth" "$out/home/auth.json"
  cp env/freehand-config.json "$out/home/config.json"
else
  auth="$HOME/.codex/auth.json"
  [[ -f $auth ]] || { echo "Codex ChatGPT sign-in missing" >&2; exit 2; }
  cp "$auth" "$out/home/auth.json"
fi
chmod 600 "$out/home/auth.json"
docker run --rm --platform linux/amd64 --cpus 2 --memory 5g \
  --add-host github.com:0.0.0.0 \
  --add-host raw.githubusercontent.com:0.0.0.0 \
  --add-host pypi.org:0.0.0.0 \
  --add-host files.pythonhosted.org:0.0.0.0 \
  -v "$out:/out" \
  -v "$PWD/prompts:/prompts:ro" \
  -v "$PWD/run/inside.sh:/run/inside.sh:ro" \
  "fh-$suffix" bash /run/inside.sh "$harness" "$model" "$instance"
cat "$out/run.json"
