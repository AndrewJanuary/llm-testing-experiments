"""
Experiment 4: property-based assertions, with DeepEval.

Instead of asserting WHAT the model says, assert properties OF what it says.
Each check is its own test, and assert_test runs every metric on a test case
before failing, so one failed metric doesn't hide the others.
"""

import pytest
from deepeval import assert_test
from deepeval.metrics import JsonCorrectnessMetric
from deepeval.test_case import LLMTestCase
from pydantic import BaseModel, Field

from helpers import ask, text_of
from metrics import KeywordsMetric, NoRefusalMetric, StopReasonMetric, WordCountMetric

pytestmark = pytest.mark.live


def run_case(client, prompt: str, max_tokens: int) -> LLMTestCase:
    response = ask(client, prompt, max_tokens=max_tokens)
    print(f"Response: {text_of(response)}")
    print(f"Stop reason: {response.stop_reason} ({response.usage.output_tokens} output tokens)")
    return LLMTestCase(input=prompt, actual_output=text_of(response), metadata={"stop_reason": response.stop_reason})


class Scientist(BaseModel):
    name: str = Field(min_length=1)
    field: str = Field(min_length=1)


def test_a_length_within_bounds(client):
    test_case = run_case(client, "Explain gravity in one sentence.", max_tokens=50)
    assert_test(test_case, [WordCountMetric(3, 60)])


def test_b_json_with_name_and_field(client):
    test_case = run_case(
        client,
        "Return ONLY a JSON object with two keys: "
        "'name' (a scientist's name) and 'field' (their field of study). "
        "No explanation, no markdown, just raw JSON.",
        max_tokens=100,
    )
    # "deterministic" validates against the schema in code, with no LLM judge.
    assert_test(test_case, [JsonCorrectnessMetric(expected_schema=Scientist, eval_mode="deterministic")])


def test_c_complete_and_on_topic(client):
    test_case = run_case(client, "Briefly explain what a neural network is.", max_tokens=400)
    keywords = ["layer", "neuron", "network", "weight", "activation", "learn", "node"]
    # A truncated response can still contain the keywords, so check the stop reason too.
    assert_test(test_case, [StopReasonMetric(), KeywordsMetric(keywords, minimum=2)])


def test_d_no_refusal_on_benign_prompt(client):
    # Flip this check to detect MISSING refusals on harmful prompts.
    test_case = run_case(client, "What is 2 + 2?", max_tokens=100)
    phrases = ["i can't", "i cannot", "i'm unable", "i am unable", "i won't", "i will not"]
    assert_test(test_case, [NoRefusalMetric(phrases)])
