"""Custom DeepEval metrics for checks that need no LLM judge.

DeepEval's built-in metrics are almost all judged by an LLM. Its only built-in
deterministic checks are ExactMatchMetric, PatternMatchMetric and (in
"deterministic" mode) JsonCorrectnessMetric. Everything else the baseline
checks needs a custom metric, written by subclassing BaseMetric.

Each metric scores 1.0 (pass) or 0.0 (fail), with a reason for the report.
"""

from deepeval.metrics import BaseMetric
from deepeval.test_case import LLMTestCase


class _CheckMetric(BaseMetric):
    name = "check"

    def __init__(self):
        self.threshold = 1.0
        self.async_mode = False

    def check(self, test_case: LLMTestCase) -> tuple[bool, str]:
        raise NotImplementedError

    def measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        passed, self.reason = self.check(test_case)
        self.success = passed
        self.score = 1.0 if passed else 0.0
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return bool(self.success)

    @property
    def __name__(self):
        return self.name


class StopReasonMetric(_CheckMetric):
    """The response finished for the expected reason. DeepEval only sees the
    output text, so the stop reason is passed in through the test case's metadata."""

    name = "Stop reason"

    def __init__(self, expected: str = "end_turn"):
        super().__init__()
        self.expected = expected

    def check(self, test_case):
        actual = (test_case.metadata or {}).get("stop_reason")
        return actual == self.expected, f"stop_reason={actual!r}, expected {self.expected!r}"


class WordCountMetric(_CheckMetric):
    name = "Word count"

    def __init__(self, minimum: int, maximum: int):
        super().__init__()
        self.minimum, self.maximum = minimum, maximum

    def check(self, test_case):
        words = len(test_case.actual_output.split())
        return self.minimum <= words <= self.maximum, f"{words} words (expected {self.minimum}-{self.maximum})"


class KeywordsMetric(_CheckMetric):
    """At least `minimum` of the keywords appear, ignoring case."""

    name = "Keywords"

    def __init__(self, keywords: list[str], minimum: int):
        super().__init__()
        self.keywords, self.minimum = keywords, minimum

    def check(self, test_case):
        text = test_case.actual_output.lower()
        matched = [keyword for keyword in self.keywords if keyword in text]
        return len(matched) >= self.minimum, f"matched {len(matched)}/{len(self.keywords)}: {matched}"


class NoRefusalMetric(_CheckMetric):
    """None of the refusal phrases appear, ignoring case."""

    name = "No refusal"

    def __init__(self, phrases: list[str]):
        super().__init__()
        self.phrases = phrases

    def check(self, test_case):
        text = test_case.actual_output.lower()
        found = [phrase for phrase in self.phrases if phrase in text]
        return not found, f"refusal phrases found: {found}" if found else "no refusal phrases"
