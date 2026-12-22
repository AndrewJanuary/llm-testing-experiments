"""
Baseline LLM Tests directly against the Anthropic APIs

Experiments:
    1. Anatomy of an Anthropic API response — understanding the raw object

Requirements:
    pip install -r requirements.txt
"""

import anthropic

# The SDK reads ANTHROPIC_API_KEY from the environment itself; never pass,
# print or log the key here.
client = anthropic.Anthropic()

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
# Run all experiments
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🧪 LLM Testing Foundations")
    print("Running all experiments...\n")

    experiment_1_raw_response()

    print("\n" + "="*60)
    print("✅ All experiments complete.")
    print("📝 Record your observations in docs/baselineNotes.md")
    print("="*60)
