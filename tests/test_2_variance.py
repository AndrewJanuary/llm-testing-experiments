"""
Experiment 2: the variance problem. The same prompt gives different outputs.

This is the fundamental challenge that makes LLM testing different.
Temperature controls randomness: 0.0 = deterministic, 1.0 = creative/varied.
Tester mindset: measure and understand the variance before writing assertions.

Pinned model: uses claude-haiku-4-5 because current models (Opus 4.7+,
Sonnet 5+, Haiku 5.5) reject non-default `temperature`. Haiku 4.5 has no
announced retirement date, but this test will break when it is retired, or when
the `anthropic` SDK is upgraded to 2.0+ (API version 2026-10-21 rejects
`temperature` on every model). This risk is accepted to keep the demonstration.
"""

import pytest

from helpers import TEMPERATURE_TEST_MODEL, ask, text_of

pytestmark = pytest.mark.live

NUM_RUNS = 5

# An open-ended prompt: every answer is "correct", but the wording should differ
# between runs. A prompt with an obvious answer (e.g. "Name one famous
# scientist" -> Marie Curie every time) hides the variance this shows.
PROMPT = "Write one sentence describing a rainy day."


def test_variance_at_temperature_1(client):
    responses = []
    for run in range(NUM_RUNS):
        response = ask(client, PROMPT, max_tokens=100, model=TEMPERATURE_TEST_MODEL, temperature=1.0)
        text = text_of(response)
        print(f"Run {run + 1}: {text}")
        responses.append(response)

    texts = [text_of(r) for r in responses]
    distinct = len(set(texts))
    print(f"\nDistinct responses: {distinct}/{NUM_RUNS}")
    if distinct == NUM_RUNS:
        print("No two responses were identical: an exact-match assertion would be unreliable.")
    else:
        print(f"{NUM_RUNS - distinct} duplicate(s): still not reliable enough for exact-match assertions.")

    # The variance itself isn't asserted: it varies from run to run, so any
    # threshold would make this test flaky. Assert properties every answer
    # should have instead.
    for response, text in zip(responses, texts):
        assert response.stop_reason == "end_turn", f"Truncated or stopped early: {response.stop_reason}"
        assert text, "Empty response"
