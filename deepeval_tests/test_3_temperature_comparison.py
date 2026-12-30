"""
Experiment 3: temperature comparison, 0.0 vs 1.0, with DeepEval.

As in the pytest version, each temperature is its own test case, through
pytest's parametrize. The distinct counts are printed, not asserted.

Pinned model: claude-haiku-4-5, because current models reject non-default
`temperature`. Breaks when Haiku 4.5 is retired or the SDK moves to 2.0+.
"""

import pytest
from deepeval import assert_test
from deepeval.metrics import PatternMatchMetric
from deepeval.test_case import LLMTestCase

from helpers import TEMPERATURE_TEST_MODEL, ask, text_of

pytestmark = pytest.mark.live

NUM_RUNS = 5
PROMPT = "Invent a name for a new ice cream flavour. Reply with the name only."


@pytest.mark.parametrize("temperature", [0.0, 1.0])
def test_temperature_comparison(client, temperature):
    answers = []
    for run in range(NUM_RUNS):
        response = ask(client, PROMPT, max_tokens=20, model=TEMPERATURE_TEST_MODEL, temperature=temperature)
        answer = text_of(response)
        print(f"Run {run + 1}: {answer}")
        answers.append(answer)
        # Not empty: at least one non-space character.
        assert_test(LLMTestCase(input=PROMPT, actual_output=answer), [PatternMatchMetric(pattern=r"(?s).*\S.*")])

    print(f"\nDistinct answers at temperature={temperature}: {len(set(answers))}/{NUM_RUNS}")
