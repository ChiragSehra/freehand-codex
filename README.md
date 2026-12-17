# Freehand vs Codex CLI on SWE-bench Lite

Paired, four-cell experiment on the ten pinned SWE-bench Lite tasks in `slice.txt`.

The completed results and limitations are in [RESULTS.md](RESULTS.md). All 40 cells ran; the official scorer resolved the same nine of ten tasks in every arm.

The two models are `gpt-6.2-astra` and `gpt-6.2-sol`, each at high reasoning effort in Freehand 0.1.5 and Codex CLI 0.177.4. The CLI pin was updated from 0.177.0 on Dec 13. ChatGPT sign-in is used for both harnesses, so calculated API list-price dollars are **estimates**, not charges. There is no per-run dollar cap under this sign-in. The outer timeout is 25 minutes per run.

## Setup

Requires Docker Desktop with amd64 emulation, Python 3.12 via `uv`, and a local ChatGPT sign-in for both CLIs. The task images are amd64. Docker's VM currently has 8 GB RAM, so run one cell at a time unless its allocation is raised.

```sh
uv venv --python 3.12
uv pip install --python .venv/bin/python 'datasets>=3,<5' 'swebench==5.0.2'
.venv/bin/python analysis/make_prompts.py
mkdir -p .private/freehand-home
FREEHAND_HOME="$PWD/.private/freehand-home" freehand login
codex login status
docker/build_all.sh
run/run_cell.sh freehand gpt-6.2-sol pytest-dev__pytest-5495
```

Credentials are copied into ignored per-run homes under `out/`. Never publish `out/`: each run contains `home/auth.json`. The container mounts only the run output, prompts, and runner; no host home or Docker socket is mounted. It has network access for model calls.

The identical prompt for both harnesses is in `prompt.template.txt`. The task slice is fixed before running. Preserve failed, timed-out, or refused runs in the results. Do not swap tasks after seeing outcomes.

## Run and analyze

`pred.diff`, `events.jsonl`, `stderr.log`, and `run.json` are saved under `out/<harness>-<model>/<instance>/`. The official scorer needs the amd64 task images registered locally; `docker/build_all.sh` does that before building the derived agent images. Its Python Docker client otherwise tries to pull an arm64 manifest on Apple Silicon.

```sh
.venv/bin/python analysis/make_jobs.py
bash run/run_matrix.sh                 # serial, stops launching after 90 minutes
.venv/bin/python analysis/make_preds.py # only tasks with all four cells
bash analysis/score.sh                  # official SWE-bench evaluation
.venv/bin/python analysis/parse_runs.py
.venv/bin/python analysis/make_tables.py
.venv/bin/python analysis/export_logs.py
```

The parser prices fresh input, cached input, cache writes, and output using the OpenAI Standard API list rates encoded in `analysis/parse_runs.py`. With ChatGPT sign-in, those dollars are counterfactual estimates. Each four-cell task is scored against the official SWE-bench Lite harness. `results/summary.csv` and `results/per_instance.csv` combine the scorer reports with token and wall-time measurements. `results/raw_logs/` contains exported events and patches but no auth files.
