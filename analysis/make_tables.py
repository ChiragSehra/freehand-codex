"""Combine measured run metrics with official SWE-bench resolution reports."""
import csv
import json
import statistics
from pathlib import Path

root = Path(__file__).resolve().parents[1]
results = root / "results"
cells = [(h, m) for m in ("gpt-6.2-astra", "gpt-6.2-sol") for h in ("freehand", "codex")]
ids = (root / "preds" / "scored_ids.txt").read_text().split()
with (results / "runs.csv").open(newline="") as fp:
    runs = {(r["harness"], r["model"], r["instance"]): r for r in csv.DictReader(fp)}
reports = {}
for h, m in cells:
    label = f"{h}-{m}"
    path = results / f"{label}.{label}.json"
    if not path.exists():
        raise SystemExit(f"Missing official scorer report: {path}")
    reports[h, m] = json.loads(path.read_text())

per_instance = []
for iid in ids:
    row = {"instance": iid}
    for h, m in cells:
        label = f"{h}-{m}"
        run = runs[h, m, iid]
        row[f"{label}_resolved"] = int(iid in reports[h, m]["resolved_ids"])
        row[f"{label}_usd"] = run["api_list_usd"]
        row[f"{label}_rc"] = run["rc"]
    per_instance.append(row)
with (results / "per_instance.csv").open("w", newline="") as fp:
    writer = csv.DictWriter(fp, fieldnames=per_instance[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(per_instance)

summary = []
for h, m in cells:
    report = reports[h, m]
    rows = [runs[h, m, iid] for iid in ids]
    spent = sum(float(row["api_list_usd"]) for row in rows)
    solved = len(report["resolved_ids"])
    summary.append({"harness": h, "model": m, "tasks": len(ids), "resolved": solved,
                    "api_list_usd": round(spent, 4),
                    "usd_per_solved": round(spent / solved, 4) if solved else "",
                    "median_wall_s": statistics.median(int(row["wall_s"]) for row in rows),
                    "median_bash_calls": statistics.median(int(row["bash_calls"] or 0) for row in rows),
                    "input_tokens": sum(int(row["input_tokens"]) for row in rows),
                    "cached_tokens": sum(int(row["cached_tokens"]) for row in rows),
                    "cache_write_tokens": sum(int(row["cache_write_tokens"] or 0) for row in rows),
                    "output_tokens": sum(int(row["output_tokens"]) for row in rows),
                    "network_flags": sum(row["network_flag"] == "True" for row in rows),
                    "test_edit_flags": sum(row["test_edit_flag"] == "True" for row in rows),
                    "failed_exits": sum(int(row["rc"]) != 0 for row in rows),
                    "scorer_errors": report["error_instances"],
                    "infra_failures": report.get("infra_failure_instances", 0)})
with (results / "summary.csv").open("w", newline="") as fp:
    writer = csv.DictWriter(fp, fieldnames=summary[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(summary)
print(f"Wrote {len(summary)} cells for {len(ids)} paired tasks")
