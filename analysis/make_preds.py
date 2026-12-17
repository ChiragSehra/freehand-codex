"""Write one official SWE-bench prediction JSONL per harness and model."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
ids = (root / "slice.txt").read_text().split()
cells = [(h, m) for m in ("gpt-6.2-astra", "gpt-6.2-sol") for h in ("freehand", "codex")]
complete = [iid for iid in ids if all((root / "out" / f"{h}-{m}" / iid / "run.json").exists() for h, m in cells)]
if not complete:
    raise SystemExit("No instances have all four cells yet")
out = root / "preds"
out.mkdir(exist_ok=True)
for h, m in cells:
    label = f"{h}-{m}"
    with (out / f"{label}.jsonl").open("w") as fp:
        for iid in complete:
            patch = (root / "out" / label / iid / "pred.diff").read_text()
            fp.write(json.dumps({"instance_id": iid, "model_name_or_path": label, "model_patch": patch}) + "\n")
    print(f"{label}: {len(complete)} predictions")
(out / "scored_ids.txt").write_text("\n".join(complete) + "\n")
