"""Helpers shared by the experiment tests."""

# Most experiments use this model. The temperature experiments are pinned to
# claude-haiku-4-5 instead; see the comment in those tests.
DEFAULT_MODEL = "claude-opus-4-6"
TEMPERATURE_TEST_MODEL = "claude-haiku-4-5"


def ask(client, prompt: str, max_tokens: int, model: str = DEFAULT_MODEL, temperature: float | None = None):
    extra = {}
    if temperature is not None:
        # SDK 1.x has no `temperature` argument; extra_body adds it to the request.
        extra["extra_body"] = {"temperature": temperature}
    return client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
        **extra,
    )


def text_of(response) -> str:
    # Join the text blocks rather than reading content[0]: current models can
    # return a thinking block first.
    return "".join(block.text for block in response.content if block.type == "text").strip()
