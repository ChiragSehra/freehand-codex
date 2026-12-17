"""Pin four runs per task in an order that leaves complete paired tasks on stop."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with (root / "jobs.txt").open("w") as fp:
    for iid in (root / "slice.txt").read_text().split():
        for model in ("gpt-6.2-sol", "gpt-6.2-astra"):
            for harness in ("freehand", "codex"):
                fp.write(f"{harness} {model} {iid}\n")
print("Wrote 40 pinned jobs")
