"""
Experiment 1: anatomy of a raw API response.

As a tester, your first job is always: understand the system under test.
Before writing a single assertion, explore the raw response object.
Tester mindset: survey testing, or recon. Explore the API response.
"""

import pytest

from helpers import DEFAULT_MODEL, ask, text_of

pytestmark = pytest.mark.live


def test_raw_response_anatomy(client):
    response = ask(client, "What is the capital of the United Kingdom? Answer in one sentence.", max_tokens=200)

    # Inspect the full response object (printed in the run log with -rA).
    print(f"Full response object:\n{response}\n")
    print(f"Response ID:    {response.id}")
    print(f"Model used:     {response.model}")
    print(f"Stop reason:    {response.stop_reason}")
    print(f"Input tokens:   {response.usage.input_tokens}")
    print(f"Output tokens:  {response.usage.output_tokens}")
    print(f"Content blocks: {[block.type for block in response.content]}")
    print(f"Text response:  {text_of(response)}")

    # stop_reason is often important for debugging:
    # "end_turn" = the model finished naturally
    # "max_tokens" = the response was cut off, a potential source of test failures
    assert response.stop_reason == "end_turn", f"Unexpected stop reason: {response.stop_reason}"
    assert response.model == DEFAULT_MODEL
    assert any(block.type == "text" for block in response.content), "No text block in the response"
    assert response.usage.input_tokens > 0 and response.usage.output_tokens > 0
    assert "london" in text_of(response).lower()
