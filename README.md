# LLM testing experiments

Experiments with techniques for testing LLM-based systems, using the Claude API.

The starting point is `src/baseline_experiments.py`, which calls the API and prints the anatomy of a raw response.

## Running locally

Running the experiments locally calls the API, so the `ANTHROPIC_API_KEY` environment variable must be set in your shell first. Only do this on a machine where it's acceptable to use that key; never commit it or put it in a file in this repo.

```sh
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...   # your key
python src/baseline_experiments.py
```

## Note on SDK versions

The `anthropic` SDK package is held below 2.0, because SDK 2.0 and later rejects the `temperature` setting the temperature tests rely on.
