"""
Experiment 3: temperature comparison, 0.0 vs 1.0.

Tester mindset: variance depends on the prompt as well as the temperature.
Each temperature is its own test case, through pytest's parametrize.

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

# An open-ended prompt with many equally good answers. A prompt with one obvious
# answer (e.g. "one word that describes the sky" -> "Blue") barely varies even at
# 1.0: temperature reshapes the model's probabilities, but can't create variety
# where the model is already near-certain.
PROMPT = "Invent a name for a new ice cream flavour. Reply with the name only."


@pytest.mark.parametrize("temperature", [0.0, 1.0])
def test_temperature_comparison(client, temperature):
    answers = []
    for run in range(NUM_RUNS):
        response = ask(client, PROMPT, max_tokens=20, model=TEMPERATURE_TEST_MODEL, temperature=temperature)
        answer = text_of(response)
        print(f"Run {run + 1}: {answer}")
        answers.append(answer)
        assert answer, "Empty response"

    print(f"\nDistinct answers at temperature={temperature}: {len(set(answers))}/{NUM_RUNS}")
    # Compare the two cases' counts in the log. At 0.0 you should see the same
    # (or nearly the same) answer repeated, and at 1.0 clear variation. Low
    # temperature reduces variance but doesn't guarantee identical output, so
    # neither count is asserted.
