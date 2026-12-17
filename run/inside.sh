#!/usr/bin/env bash
# Runs inside one SWE-bench task image.
set -uo pipefail
harness=$1 model=$2 instance=$3
cd /testbed || exit 2
git config --global --add safe.directory /testbed
started=$(date +%s)
if [[ $harness == freehand ]]; then
  export FREEHAND_HOME=/out/home
  timeout 1500 freehand -p - --model "$model" --effort high --json \
    < "/prompts/$instance.txt" > /out/events.jsonl 2> /out/stderr.log
  rc=$?
else
  export CODEX_HOME=/out/home
  timeout 1500 codex exec --json --skip-git-repo-check --yolo -C /testbed \
    --model "$model" -c model_reasoning_effort=high -c web_search=disabled - \
    < "/prompts/$instance.txt" > /out/events.jsonl 2> /out/stderr.log
  rc=$?
fi
ended=$(date +%s)
git add -A -N .
git diff --binary > /out/pred.diff
printf '{"harness":"%s","model":"%s","instance":"%s","rc":%d,"wall_s":%d}\n' \
  "$harness" "$model" "$instance" "$rc" "$((ended-started))" > /out/run.json
exit 0
