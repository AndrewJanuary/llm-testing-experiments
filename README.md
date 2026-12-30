# LLM testing experiments

Experiments with techniques for testing LLM-based systems, using the Claude API.

The pytest version calls the Anthropic SDK directly. Each experiment is a test file in `tests/` (`test_1_response_anatomy.py` to `test_4_property_assertions.py`), and the tests run in that order:

| # | Experiment | Model |
|---|---|---|
| 1 | Raw response anatomy: inspect the full response object | `claude-opus-4-6` |
| 2 | Variance: the same open-ended prompt 5 times at `temperature=1.0` | `claude-haiku-4-5` |
| 3 | Temperature comparison: an open-ended prompt, 5 runs each at `temperature=0.0` and `1.0` | `claude-haiku-4-5` |
| 4 | Property-based assertions: length, JSON shape, a complete (not truncated) answer with topic keywords, and refusal detection | `claude-opus-4-6` |

Experiments 2 and 3 are pinned to `claude-haiku-4-5`, because newer models reject non-default `temperature` values. Each of experiment 4's checks is a separate test, so one failure doesn't stop the others. Experiments 2 and 3 print the number of distinct answers but don't assert on it, because variance itself varies between runs. Every test is marked `live`, because it calls the API.

## Running the experiments

The experiments call the Claude API, which needs an API key and spends credit. They're designed to run in GitHub Actions, so the key stays in GitHub and never touches your machine.

> **Common sense reminder: think carefully about where you use personal API keys and credentials.** If you're using a company-owned device, follow your employer's policy on API keys and devices. Only complete tasks involving API keys and credentials on a device where it's acceptable to do so.

1. **Fork** this repo. Secrets aren't copied to forks, so the workflow can only use the key you add.
2. **Enable Actions** in your fork, from its Actions tab. Forks start with workflows turned off.
3. **Set a monthly spend limit** on your Claude Platform account before you create a key, and keep the limit low.
4. **Create an environment** called `anthropic-live`: in your fork, go to Settings → Environments → New environment.
   - Under **Required reviewers**, add yourself, so that every run waits for your approval.
   - Add the key as an **environment secret** named `ANTHROPIC_API_KEY`.
5. **Start a run:** go to Actions → pytest tests → Run workflow, type `run` in the confirmation box, and approve the run when GitHub asks.
6. **Read the output** in the run's job summary.

## promptfoo version

`promptfoo/` repeats the same experiments with [promptfoo](https://www.promptfoo.dev/), pinned to 0.128.0, to compare it with the hand-written Python:

- `baseline.yaml`: experiments 1 and 4, using only promptfoo's built-in checks (for example `is-json`, `word-count`, `finish-reason`, `cost` and `not-is-refusal`).
- `variance.yaml`: experiments 2 and 3, run 5 times at temperature 0.0 and 1.0.

Run it with Actions → promptfoo tests → Run workflow, using the same `anthropic-live` environment and approval as the live tests. The results table is in the run log, and promptfoo's HTML reports are saved as the run's `promptfoo-reports` artifact.

**Limitation to consider:** promptfoo checks each response on its own. It has no built-in check that compares repeated runs, such as counting distinct answers, which is the main result of experiments 2 and 3. Here the repeats are compared by eye in the HTML report; asserting on variance would need custom code outside promptfoo.

## DeepEval version

`deepeval_tests/` repeats the same experiments with [DeepEval](https://deepeval.com/), pinned to 4.3.7. It has the same layout as `tests/`, with one test file per experiment. Each check is a DeepEval metric, run with `assert_test`.

**No LLM judge, for now (on purpose).** DeepEval is built around metrics scored by a judge model, but this version leaves them out. It runs the same fixed checks as the pytest and promptfoo versions, so the tools can be compared like for like. Every check gives the same result each run, and the only API calls are the ones that generate answers. Trying a judged metric, with Claude as the judge, is a planned follow-up.

- **Built-in metrics:** DeepEval's are almost all judged by an LLM. Its only built-in checks that don't need a judge are `PatternMatchMetric`, `ExactMatchMetric` and `JsonCorrectnessMetric` in `deterministic` mode.
- **Custom metrics:** the other checks (stop reason, word count, keywords and refusal phrases) are custom metrics in `deepeval_tests/metrics.py`.
- **Generating answers:** DeepEval scores outputs but doesn't generate them, so the tests call the model themselves, as in `tests/`.

Run it with Actions → DeepEval tests → Run workflow.

## Making notes

`docs/baselineNotes.md` holds the observations from this repo's own runs. Use it as an example for recording your own. Each section has prompts in italics, covering what to look for in the API responses and log outputs.

## SDK versions

The `anthropic` SDK package is held below 2.0, because SDK 2.0 and later rejects the `temperature` setting that experiments 2 and 3 rely on.
