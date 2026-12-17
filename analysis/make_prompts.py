"""Generate the pinned task prompts without changing their problem statements."""
from pathlib import Path
from datasets import load_dataset

root = Path(__file__).resolve().parents[1]
ids = (root / "slice.txt").read_text().split()
rows = {r["instance_id"]: r for r in load_dataset("SWE-bench/SWE-bench_Lite", split="test")}
missing = set(ids) - rows.keys()
if missing:
    raise SystemExit(f"Missing dataset IDs: {sorted(missing)}")
template = (root / "prompt.template.txt").read_text()
out = root / "prompts"
out.mkdir(exist_ok=True)
for iid in ids:
    (out / f"{iid}.txt").write_text(template.replace("(the problem_statement of the instance, unchanged)", rows[iid]["problem_statement"]))
print(f"Wrote {len(ids)} prompts")
