# LLM testing experiments

Experiments with techniques for testing LLM-based systems, using the Claude API.

The starting point is `src/baseline_experiments.py`, which runs four experiments in order:

| # | Experiment | Model |
|---|---|---|
| 1 | Raw response anatomy: inspect the full response object | `claude-opus-4-6` |
| 2 | Variance: the same open-ended prompt 5 times at `temperature=1.0` | `claude-haiku-4-5` |
| 3 | Temperature comparison: an open-ended prompt, 5 runs each at `temperature=0.0` and `1.0` | `claude-haiku-4-5` |
| 4 | Property-based assertions: length, JSON shape, a complete (not truncated) answer with topic keywords, and refusal detection | `claude-opus-4-6` |

Experiments 2 and 3 are pinned to `claude-haiku-4-5`, because newer models reject non-default `temperature` values. Experiment 4 uses plain `assert`s, so the first failed check stops the run.

Observations are recorded in `docs/baselineNotes.md`.

## Running locally

Running the experiments locally calls the API, so the `ANTHROPIC_API_KEY` environment variable must be set in your shell first. Only do this on a machine where it's acceptable to use that key; never commit it or put it in a file in this repo.

```sh
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...   # your key
python src/baseline_experiments.py
```

## Note on SDK versions

The `anthropic` SDK package is held below 2.0, because SDK 2.0 and later rejects the `temperature` setting that experiments 2 and 3 rely on.
