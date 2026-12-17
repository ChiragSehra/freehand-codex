"""Export reviewable run logs without copying any authentication files."""
import json
import shutil
from pathlib import Path

root = Path(__file__).resolve().parents[1]
dest = root / "results" / "raw_logs"
count = 0
for record in sorted((root / "out").glob("*/*/run.json")):
    source = record.parent
    target = dest / source.parent.name / source.name
    target.mkdir(parents=True, exist_ok=True)
    for name in ("run.json", "events.jsonl", "stderr.log", "pred.diff"):
        shutil.copyfile(source / name, target / name)
    if source.parent.name.startswith("freehand-"):
        meta = list((source / "home" / "sessions").glob("*/.state/meta.json"))
        if len(meta) == 1:
            data = json.loads(meta[0].read_text())
            (target / "meta.json").write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    count += 1
print(f"Exported {count} runs to {dest}; no home or auth files copied")
