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

## Running the experiments

The experiments call the Claude API, which needs an API key and spends credit. They're designed to run in GitHub Actions, so the key stays in GitHub and never touches your machine.

> **Common sense reminder: think carefully about where you use personal API keys and credentials.** If you're using a company-owned device, follow your employer's policy on API keys and devices. Only complete tasks involving API keys and credentials on a device where it's acceptable to do so.

1. **Fork** this repo. Secrets aren't copied to forks, so the workflow can only use the key you add.
2. **Enable Actions** in your fork, from its Actions tab. Forks start with workflows turned off.
3. **Set a monthly spend limit** on your Claude Platform account before you create a key, and keep the limit low.
4. **Create an environment** called `anthropic-live`: in your fork, go to Settings → Environments → New environment.
   - Under **Required reviewers**, add yourself, so that every run waits for your approval.
   - Add the key as an **environment secret** named `ANTHROPIC_API_KEY`.
5. **Start a run:** go to Actions → Live tests → Run workflow, type `run` in the confirmation box, and approve the run when GitHub asks.
6. **Read the output** in the run's job summary.

## Making notes

`docs/baselineNotes.md` holds the observations from this repo's own runs. Use it as an example for recording your own. Each section has prompts in italics, covering what to look for in the API responses and log outputs.

## SDK versions

The `anthropic` SDK package is held below 2.0, because SDK 2.0 and later rejects the `temperature` setting that experiments 2 and 3 rely on.
