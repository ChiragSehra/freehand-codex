# Freehand vs Codex CLI: pinned SWE-bench Lite slice

Completed December 15, 2026. The experiment used ten fixed tasks and four cells per task: Freehand and Codex CLI, each using `gpt-6.2-astra` or `gpt-6.2-sol` at high reasoning effort. All 40 completed cells produced patches and were evaluated with the official SWE-bench Lite scorer.

| Harness | Model | Resolved | Estimated API list cost | Estimated cost per solved | Median recorded wall time | Median shell calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Freehand | Astra | 9/10 | $2.465 | $0.274 | 42.5 s | 5 |
| Codex CLI | Astra | 9/10 | $3.536 | $0.393 | 53 s | 14 |
| Freehand | Sol | 9/10 | $0.995 | $0.111 | 71 s | 8 |
| Codex CLI | Sol | 9/10 | $1.735 | $0.193 | 94 s | 19.5 |

Every arm resolved the same nine tasks and failed `astropy__astropy-7746`. The official reports recorded no scorer errors, infrastructure failures, empty patches, or incomplete evaluations. There is no observed resolution difference in this slice.

Freehand used 69.7% of Codex's estimated API list cost on Astra and 57.4% on Sol. It was cheaper on every Astra task and nine of ten Sol tasks. The observed advantage is in token use and estimated cost for these particular runs. Ten tasks and one completed run per cell are insufficient for a general quality or cost ranking.

## Measurement and limits

- Both CLIs used ChatGPT sign-in, at the user's request. Dollar amounts apply the Standard API list rates encoded in `analysis/parse_runs.py` to recorded fresh input, cached input, cache writes, and output tokens. They are **counterfactual estimates, not actual charges**. ChatGPT sign-in gave no per-run dollar cap or actual spend meter.
- Freehand was pinned at 0.1.5 and Codex CLI at 0.177.4. The ten task IDs, identical prompt, images, configuration, and relevant file hashes are in `slice.txt`, `prompt.template.txt`, and `results/environment.json`. The host was arm64 and ran amd64 task images through Docker Desktop emulation, one cell at a time because its VM had 8 GB RAM.
- The cost and run summaries cover the 40 completed cells.
- The Codex/Astra `pytest-dev__pytest-5103` cell recorded 11,828 seconds of wall time. Mac power logs show clamshell sleep during the run, including a sleep at 13:26 and wake at 16:16 IST on December 15. Treat that cell's wall time as a host timing artifact rather than an agent latency measurement. The reported median for Codex/Astra is unaffected by this single high outlier, but latency comparisons remain descriptive.
- All 40 measured cells exited with code 0 and nonempty patches. The command audit found no flagged network attempts or test-file edits. The scorer found no infrastructure failures. Its result is the pass/fail measure; local agent test claims were not substituted for it.

## Evidence

- `results/summary.csv`: four-cell totals, token counts, medians, and audit counts.
- `results/per_instance.csv`: resolution and estimated cost for each paired task.
- `results/runs.csv`: per-run token, time, patch-size, and command metrics.
- `results/<harness>-<model>.<harness>-<model>.json`: four official SWE-bench scorer reports.
- `preds/`: the ten predictions submitted for each arm; `results/raw_logs/`: exported patches and event logs without authentication files.
- `README.md`: setup and reproduction commands.

The local `out/` and `.private/` directories contain authentication material and must remain unshared. The repository's tracked results and exported logs contain no copied auth files.
