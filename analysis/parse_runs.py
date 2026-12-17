"""Extract token and run metrics; dollar values are API list-price estimates."""
import csv
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
prices = {"gpt-6.2-astra": (8.0, 0.4, 10.0, 40.0), "gpt-6.2-sol": (2.0, 0.1, 2.5, 10.0)}
fields = ["instance", "harness", "model", "rc", "wall_s", "input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens", "bash_calls", "context_edits", "model_calls", "api_list_usd", "patch_bytes", "network_flag", "test_edit_flag"]


def usage(harness: str, folder: Path) -> dict:
    if harness == "freehand":
        files = list((folder / "home" / "sessions").glob("*/.state/meta.json"))
        if len(files) != 1:
            raise ValueError(f"Expected one Freehand meta.json, got {len(files)}")
        m = json.loads(files[0].read_text())
        return dict(input_tokens=m.get("input_tokens", 0), cached_tokens=m.get("cached_tokens", 0),
                    cache_write_tokens=m.get("cache_write_tokens", 0), output_tokens=m.get("output_tokens", 0),
                    bash_calls=m.get("bash_calls", 0), context_edits=m.get("transcript_edits", 0),
                    model_calls=m.get("model_calls", 0))
    t = dict(input_tokens=0, cached_tokens=0, cache_write_tokens=0, output_tokens=0,
             bash_calls=0, context_edits=None, model_calls=None)
    for line in (folder / "events.jsonl").read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "turn.completed":
            u = event.get("usage") or {}
            t["input_tokens"] += u.get("input_tokens", 0)
            t["cached_tokens"] += u.get("cached_input_tokens", 0)
            t["cache_write_tokens"] += u.get("cache_write_input_tokens", 0)
            t["output_tokens"] += u.get("output_tokens", 0)
        elif event.get("type") == "item.completed" and (event.get("item") or {}).get("type") == "command_execution":
            t["bash_calls"] += 1
    return t


def network_attempted(harness: str, folder: Path) -> bool:
    """Scan agent command fields, excluding tool output and issue text."""
    commands = []
    for line in (folder / "events.jsonl").read_text(errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if harness == "freehand" and event.get("type") == "tool_start":
            commands.append((event.get("args") or {}).get("command", ""))
        elif harness == "codex" and event.get("type") == "item.started":
            item = event.get("item") or {}
            if item.get("type") == "command_execution":
                commands.append(item.get("command", ""))
    return any(re.search(r"\b(?:git\s+(?:fetch|clone|pull)|pip\s+(?:download|install)|curl\s|wget\s)", command)
               for command in commands)


def main() -> None:
    rows = []
    for record in sorted((root / "out").glob("*/*/run.json")):
        folder = record.parent
        run = json.loads(record.read_text())
        h, model = run["harness"], run["model"]
        try:
            u = usage(h, folder)
        except (ValueError, FileNotFoundError) as exc:
            print(f"Usage unavailable for {folder}: {exc}")
            u = dict(input_tokens=0, cached_tokens=0, cache_write_tokens=0, output_tokens=0,
                     bash_calls=0, context_edits=None, model_calls=None)
        inp, cached, written, output = (u[k] for k in ("input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens"))
        fresh_price, cache_price, write_price, output_price = prices[model]
        usd = ((inp - cached - written) * fresh_price + cached * cache_price
               + written * write_price + output * output_price) / 1_000_000
        network = network_attempted(h, folder)
        patch = (folder / "pred.diff").read_text(errors="replace")
        changed = re.findall(r"^diff --git a/(.+?) b/", patch, re.MULTILINE)
        test_edit = any(p.startswith(("test/", "tests/", "testing/")) or
                        Path(p).name.startswith("test_") or Path(p).name.endswith("_test.py")
                        for p in changed)
        rows.append({**run, **u, "api_list_usd": round(usd, 6),
                     "patch_bytes": len(patch.encode()), "network_flag": network,
                     "test_edit_flag": test_edit})
    out = root / "results"
    out.mkdir(exist_ok=True)
    with (out / "runs.csv").open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {out / 'runs.csv'}")


if __name__ == "__main__":
    main()
