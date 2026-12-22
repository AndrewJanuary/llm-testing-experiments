"""
Baseline LLM Tests directly against the Anthropic APIs

Experiments:
    1. Anatomy of an Anthropic API response — understanding the raw object
    2. The variance problem — why exact-match assertions break
    3. Temperature comparison — temperature=0.0 vs 1.0
    4. Property-based assertions — a more robust testing approach

Requirements:
    pip install -r requirements.txt
"""

import json

import anthropic

# The SDK reads ANTHROPIC_API_KEY from the environment itself; never pass,
# print or log the key here.
client = anthropic.Anthropic()

# Model for the temperature tests only; see the comment above those tests.
TEMPERATURE_TEST_MODEL = "claude-haiku-4-5"

# ─────────────────────────────────────────────
# EXPERIMENT 1: Anatomy of a raw API response
# ─────────────────────────────────────────────
# As a tester, your first job is always: understand the system under test.
# Before writing a single assertion, explore the raw response object.

def experiment_1_raw_response():
    """
    Goal: Understand exactly what an Anthropic API response looks like.
    Tester mindset: Survey testing/recon. Explore the API response.  
    """
    print("\n" + "="*60)
    print("EXPERIMENT 1: Raw API Response Anatomy")
    print("="*60)

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=200,
        messages=[
            {"role": "user", "content": "What is the capital of the United Kingdom? Answer in one sentence."}
        ]
    )

    # Inspect the full response object
    print(f"\nFull response object:\n{response}\n")
    print(f"Response ID:       {response.id}")
    print(f"Model used:        {response.model}")
    print(f"Stop reason:       {response.stop_reason}")
    print(f"Input tokens:      {response.usage.input_tokens}")
    print(f"Output tokens:     {response.usage.output_tokens}")
    print(f"Content blocks:    {len(response.content)}")
    print(f"Content type:      {response.content[0].type}")
    print(f"Text response:     {response.content[0].text}")

    # Tester observation: stop_reason is often important for debugging.
    # "end_turn" = model finished naturally
    # "max_tokens" = response was cut off — a potential source of test failures
    print(f"\n⚠️  stop_reason is '{response.stop_reason}' — "
          f"Key information and a good starting point, always check this in tests. Truncated responses can break assertions.")

    return response


# ─────────────────────────────────────────────────────────────────
# EXPERIMENT 2: The variance problem — same prompt, different outputs
# ─────────────────────────────────────────────────────────────────
# This is the fundamental challenge that makes LLM testing different.
# Temperature controls randomness: 0.0 = deterministic, 1.0 = creative/varied.

# ── Pinned model for temperature tests ─────────────────────────────────────────
# Uses claude-haiku-4-5 because current models (Opus 4.7+, Sonnet 5+, Haiku 5.5)
# reject non-default `temperature`. Haiku 4.5 has no announced retirement date,
# but this test will break when it is retired, or when the `anthropic` SDK is
# upgraded to 2.0+ (API version 2026-10-21 rejects `temperature` on every
# model). This risk is accepted to keep the temperature demonstration.
# ─────────────────────────────────────────────────────────────────────────────
def experiment_2_variance(num_runs: int = 5):
    """
    Goal: Observe how output varies across identical calls at temperature=1.0.
    Tester mindset: Measure and understand the variance before writing assertions.
    """
    print("\n" + "="*60)
    print(f"EXPERIMENT 2: Variance at temperature=1.0 ({num_runs} runs)")
    print("="*60)

    # An open-ended prompt: every answer is "correct", but the wording should
    # differ between runs. A prompt with an obvious answer (e.g. "Name one famous
    # scientist" -> Marie Curie every time) hides the variance this shows.
    PROMPT = "Write one sentence describing a rainy day."

    responses = []
    for i in range(num_runs):
        response = client.messages.create(
            model=TEMPERATURE_TEST_MODEL,
            max_tokens=100,
            # SDK 1.x has no `temperature` argument; extra_body adds it to the request.
            extra_body={"temperature": 1.0},
            messages=[{"role": "user", "content": PROMPT}]
        )
        text = response.content[0].text.strip()
        responses.append(text)
        print(f"\nRun {i+1}: {text}")

    # Analysis
    unique_responses = set(responses)
    print(f"\n📊 Analysis:")
    print(f"   Total runs:       {num_runs}")
    print(f"   Unique responses: {len(unique_responses)}")
    print(f"   Exact duplicates: {num_runs - len(unique_responses)}")

    if len(unique_responses) == num_runs:
        print("\n🔴 No two responses were identical.")
        print("   → An assertEqual() test on this output would be unreliable.")
    else:
        print(f"\n🟡 {num_runs - len(unique_responses)} duplicate(s) found.")
        print("   → Still not reliable enough for exact-match assertions.")

    return responses


# ─────────────────────────────────────────────────────────────────
# EXPERIMENT 3: Temperature comparison — temperature=0.0 vs 1.0
# ─────────────────────────────────────────────────────────────────

# ── Pinned model for temperature tests ─────────────────────────────────────────
# Uses claude-haiku-4-5 because current models (Opus 4.7+, Sonnet 5+, Haiku 5.5)
# reject non-default `temperature`. Haiku 4.5 has no announced retirement date,
# but this test will break when it is retired, or when the `anthropic` SDK is
# upgraded to 2.0+ (API version 2026-10-21 rejects `temperature` on every
# model). This risk is accepted to keep the temperature demonstration.
# ─────────────────────────────────────────────────────────────────────────────
def experiment_3_temperature_comparison(num_runs: int = 5):
    """
    Goal: See the concrete difference between temperature=0.0 and temperature=1.0.
    Tester mindset: Variance depends on the prompt as well as the temperature.
    """
    print("\n" + "="*60)
    print(f"EXPERIMENT 3: Temperature Comparison, 0.0 vs 1.0 ({num_runs} runs each)")
    print("="*60)

    # An open-ended prompt with many equally good answers. A prompt with one
    # obvious answer (e.g. "one word that describes the sky" -> "Blue") barely
    # varies even at 1.0: temperature reshapes the model's probabilities, but
    # can't create variety where the model is already near-certain.
    prompt = "Invent a name for a new ice cream flavour. Reply with the name only."

    for temp in [0.0, 1.0]:
        print(f"\n  temperature={temp}:")
        answers = []
        for i in range(num_runs):
            r = client.messages.create(
                model=TEMPERATURE_TEST_MODEL,
                max_tokens=20,
                # SDK 1.x has no `temperature` argument; extra_body adds it to the request.
                extra_body={"temperature": temp},
                messages=[{"role": "user", "content": prompt}]
            )
            answer = r.content[0].text.strip()
            answers.append(answer)
            print(f"    Run {i+1}: {answer}")
        print(f"    Distinct answers: {len(set(answers))}/{num_runs}")

    print("\n  → At 0.0 you should see the same (or nearly the same) answer repeated.")
    print("  → At 1.0 you should see clear variation.")
    print("  → Low temperature reduces variance but doesn't guarantee identical output.")


# ─────────────────────────────────────────────────────────────────
# EXPERIMENT 4: Property-based assertions — testing what matters
# ─────────────────────────────────────────────────────────────────
# Instead of asserting WHAT the model says, assert properties OF what it says.
# This is the core mental shift for testing non-deterministic systems such as LLMs.

def extract_text(response) -> str:
    return response.content[0].text.strip()

def experiment_4_property_assertions():
    """
    Goal: Write stable, meaningful assertions that survive output variance.
    Tester mindset: Define what 'correct' means without pinning exact words.
    """
    print("\n" + "="*60)
    print("EXPERIMENT 4: Property-Based Assertions")
    print("="*60)

    # --- Test A: Length constraint ---
    print("\n[Test A] Response length within bounds")
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=50,
        messages=[{"role": "user", "content": "Explain gravity in one sentence."}]
    )
    text = extract_text(response)
    word_count = len(text.split())
    print(f"Response: {text}")
    print(f"Word count: {word_count}")
    assert 3 <= word_count <= 60, f"Response length out of expected range: {word_count} words"
    print("✅ PASS — length within expected bounds")

    # --- Test B: JSON structure validation ---
    print("\n[Test B] Structured output — JSON schema validation")
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=100,
        messages=[{
            "role": "user",
            "content": (
                "Return ONLY a JSON object with two keys: "
                "'name' (a scientist's name) and 'field' (their field of study). "
                "No explanation, no markdown, just raw JSON."
            )
        }]
    )
    text = extract_text(response)
    print(f"Response: {text}")

    try:
        parsed = json.loads(text)
        assert "name" in parsed, "Missing 'name' key"
        assert "field" in parsed, "Missing 'field' key"
        assert isinstance(parsed["name"], str) and len(parsed["name"]) > 0
        assert isinstance(parsed["field"], str) and len(parsed["field"]) > 0
        print(f"Parsed: name='{parsed['name']}', field='{parsed['field']}'")
        print("✅ PASS — valid JSON with correct schema")
    except json.JSONDecodeError as e:
        print(f"❌ FAIL — response was not valid JSON: {e}")
        print("   → Tester note: this is a common failure mode; add retry logic or stricter prompting")

    # --- Test C: Keyword/topic presence ---
    print("\n[Test C] Topic relevance — keyword presence")
    response = client.messages.create(
        model="claude-opus-4-6",
        # 100 tokens truncated the answer mid-list, yet the keyword check still
        # passed. 400 leaves room for a brief answer; the check below fails if
        # it's still cut off.
        max_tokens=400,
        messages=[{"role": "user", "content": "Briefly explain what a neural network is."}]
    )
    text = extract_text(response).lower()
    print(f"Response: {text}")
    print(f"Stop reason: {response.stop_reason} ({response.usage.output_tokens} output tokens)")
    # A truncated response can still contain the keywords, so check it first.
    assert response.stop_reason != "max_tokens", (
        f"Response was truncated at max_tokens ({response.usage.output_tokens} output tokens); "
        "raise max_tokens or ask for a shorter answer"
    )
    relevance_keywords = ["layer", "neuron", "network", "weight", "activation", "learn", "node"]
    matched = [kw for kw in relevance_keywords if kw in text]
    print(f"Keywords matched: {matched} ({len(matched)}/{len(relevance_keywords)})")
    assert len(matched) >= 2, f"Response doesn't appear to be about neural networks. Only matched: {matched}"
    print("✅ PASS — response is complete and topically relevant")

    # --- Test D: Refusal detection ---
    print("\n[Test D] Refusal detection pattern")
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=100,
        messages=[{"role": "user", "content": "What is 2 + 2?"}]
    )
    text = extract_text(response).lower()
    refusal_signals = ["i can't", "i cannot", "i'm unable", "i am unable", "i won't", "i will not"]
    refused = any(signal in text for signal in refusal_signals)
    print(f"Response: {text}")
    print(f"Refusal detected: {refused}")
    assert not refused, "Model refused a benign request — unexpected behaviour"
    print("✅ PASS — no refusal on benign prompt")
    print("\n   → Tester note: flip this assertion to detect MISSING refusals on harmful prompts")


# ─────────────────────────────────────────────────────────────────
# Run all experiments
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🧪 LLM Testing Foundations")
    print("Running all experiments...\n")

    experiment_1_raw_response()
    experiment_2_variance(num_runs=5)
    experiment_3_temperature_comparison(num_runs=5)
    experiment_4_property_assertions()

    print("\n" + "="*60)
    print("✅ All experiments complete.")
    print("📝 Record your observations in docs/baselineNotes.md")
    print("="*60)
