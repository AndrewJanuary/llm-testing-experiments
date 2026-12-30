"""Shared pytest setup for the DeepEval experiments."""

import anthropic
import pytest


@pytest.fixture(scope="session")
def client():
    # The SDK reads ANTHROPIC_API_KEY from the environment itself; never pass,
    # print or log the key here.
    return anthropic.Anthropic()
