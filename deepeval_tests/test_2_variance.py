"""
Experiment 2: the variance problem, with DeepEval.

DeepEval checks each output on its own, like promptfoo, so it has no way to
assert on variance. The distinct count is printed, and each output gets the
same property checks as the pytest version.

Pinned model: claude-haiku-4-5, because current models reject non-default
`temperature`. Breaks when Haiku 4.5 is retired or the SDK moves to 2.0+.
"""

import pytest
from deepeval import assert_test
from deepeval.metrics import PatternMatchMetric
from deepeval.test_case import LLMTestCase

from helpers import TEMPERATURE_TEST_MODEL, ask, text_of
from metrics import StopReasonMetric

pytestmark = pytest.mark.live

NUM_RUNS = 5
PROMPT = "Write one sentence describing a rainy day."


def test_variance_at_temperature_1(client):
    test_cases = []
    for run in range(NUM_RUNS):
        response = ask(client, PROMPT, max_tokens=100, model=TEMPERATURE_TEST_MODEL, temperature=1.0)
        print(f"Run {run + 1}: {text_of(response)}")
        test_cases.append(
            LLMTestCase(input=PROMPT, actual_output=text_of(response), metadata={"stop_reason": response.stop_reason})
        )

    print(f"\nDistinct responses: {len({tc.actual_output for tc in test_cases})}/{NUM_RUNS}")
    for test_case in test_cases:
        # Not empty: at least one non-whitespace character, as in experiment 3.
        assert_test(test_case, [StopReasonMetric(), PatternMatchMetric(pattern=r"(?s).*\S.*")])
