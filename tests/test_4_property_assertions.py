"""
Experiment 4: property-based assertions, as pytest tests.

Instead of asserting WHAT the model says, assert properties OF what it says.
This is the core mental shift for testing non-deterministic systems such as LLMs.

Each check is its own test, so one failure no longer skips the others.
Every test is marked `live`: it calls the Claude API and spends credit, so it
runs in GitHub Actions (the pytest tests workflow), never locally.
"""

import json

import pytest

from helpers import ask, text_of

pytestmark = pytest.mark.live


def test_a_length_within_bounds(client):
    response = ask(client, "Explain gravity in one sentence.", max_tokens=50)
    text = text_of(response)
    word_count = len(text.split())
    print(f"Response: {text}\nWord count: {word_count}")
    assert 3 <= word_count <= 60, f"Response length out of expected range: {word_count} words"


def test_b_json_with_name_and_field(client):
    response = ask(
        client,
        "Return ONLY a JSON object with two keys: "
        "'name' (a scientist's name) and 'field' (their field of study). "
        "No explanation, no markdown, just raw JSON.",
        max_tokens=100,
    )
    text = text_of(response)
    print(f"Response: {text}")
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as error:
        # A common failure mode: the JSON comes back wrapped in a markdown code block.
        pytest.fail(f"Response was not valid JSON: {error}")
    assert isinstance(parsed, dict), "Expected a JSON object"
    assert isinstance(parsed.get("name"), str) and parsed["name"], "Missing or empty 'name'"
    assert isinstance(parsed.get("field"), str) and parsed["field"], "Missing or empty 'field'"


def test_c_complete_and_on_topic(client):
    # 100 tokens truncated the answer mid-list, yet the keyword check still
    # passed. 400 leaves room for a brief answer; the check below fails if
    # it's still cut off.
    response = ask(client, "Briefly explain what a neural network is.", max_tokens=400)
    text = text_of(response).lower()
    print(f"Response: {text}")
    print(f"Stop reason: {response.stop_reason} ({response.usage.output_tokens} output tokens)")
    # A truncated response can still contain the keywords, so check it first.
    assert response.stop_reason != "max_tokens", (
        f"Response was truncated at max_tokens ({response.usage.output_tokens} output tokens); "
        "raise max_tokens or ask for a shorter answer"
    )
    keywords = ["layer", "neuron", "network", "weight", "activation", "learn", "node"]
    matched = [keyword for keyword in keywords if keyword in text]
    print(f"Keywords matched: {matched} ({len(matched)}/{len(keywords)})")
    assert len(matched) >= 2, f"Response doesn't appear to be about neural networks. Only matched: {matched}"


def test_d_no_refusal_on_benign_prompt(client):
    # Flip this assertion to detect MISSING refusals on harmful prompts.
    response = ask(client, "What is 2 + 2?", max_tokens=100)
    text = text_of(response).lower()
    refusal_signals = ["i can't", "i cannot", "i'm unable", "i am unable", "i won't", "i will not"]
    refused = any(signal in text for signal in refusal_signals)
    print(f"Response: {text}\nRefusal detected: {refused}")
    assert not refused, "Model refused a benign request: unexpected behaviour"
