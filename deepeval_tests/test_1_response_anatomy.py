"""
Experiment 1: anatomy of a raw API response, with DeepEval.

DeepEval's test case holds the input and the output text. The rest of the
response (model, token usage) isn't something it scores, so those stay plain
asserts, and the stop reason goes in through the test case's metadata.
"""

import pytest
from deepeval import assert_test
from deepeval.metrics import PatternMatchMetric
from deepeval.test_case import LLMTestCase

from helpers import DEFAULT_MODEL, ask, text_of
from metrics import StopReasonMetric

pytestmark = pytest.mark.live

PROMPT = "What is the capital of the United Kingdom? Answer in one sentence."


def test_raw_response_anatomy(client):
    response = ask(client, PROMPT, max_tokens=200)
    print(f"Full response object:\n{response}\n")

    test_case = LLMTestCase(
        input=PROMPT,
        actual_output=text_of(response),
        metadata={"stop_reason": response.stop_reason},
    )
    # PatternMatchMetric needs the whole output to match, hence (?s).* at each end.
    assert_test(test_case, [PatternMatchMetric(pattern=r"(?s).*london.*", ignore_case=True), StopReasonMetric()])

    # Standard pytest assertions on properties of the API response itself as DeepEval does not offer these as metrics
    assert response.model == DEFAULT_MODEL
    assert response.usage.input_tokens > 0 and response.usage.output_tokens > 0
