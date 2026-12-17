#!/usr/bin/env bash
# Launch the pinned jobs serially, with a 90-minute launch window.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -f jobs.txt ]] || .venv/bin/python analysis/make_jobs.py
window_seconds=${RUN_WINDOW_SECONDS:-5400}
deadline=$(( $(date +%s) + window_seconds ))
while read -r harness model instance; do
  out="out/$harness-$model/$instance"
  [[ -e "$out/run.json" ]] && continue
  if (( $(date +%s) >= deadline )); then
    echo "90-minute launch window ended; leaving remaining jobs unstarted"
    break
  fi
  suffix=${instance//__/_1776_}
  docker image inspect "fh-$suffix" >/dev/null || { echo "Missing agent image for $instance" >&2; exit 1; }
  echo "Starting $harness $model $instance at $(date -u +%FT%TZ)"
  bash run/run_cell.sh "$harness" "$model" "$instance"
  .venv/bin/python analysis/parse_runs.py
  if rg -qi 'stopped_usage_limit|usage limit|usage_limit_exceeded|invalid_grant|sign-in is no longer valid' "$out/events.jsonl" "$out/stderr.log"; then
    echo "ChatGPT authentication or usage limit failed; stopping launches"
    break
  fi
done < jobs.txt
