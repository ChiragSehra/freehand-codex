#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -f preds/scored_ids.txt ]] || { echo "Run analysis/make_preds.py first" >&2; exit 2; }
ids=()
while IFS= read -r id; do
  [[ -n $id ]] && ids+=("$id")
done < preds/scored_ids.txt
for model in gpt-6.2-astra gpt-6.2-sol; do
  for harness in freehand codex; do
    label="$harness-$model"
    .venv/bin/python -m swebench.harness.run_evaluation \
      --dataset_name SWE-bench/SWE-bench_Lite \
      --predictions_path "preds/$label.jsonl" \
      --instance_ids "${ids[@]}" \
      --max_workers 1 --run_id "$label" --report_dir results
  done
done
