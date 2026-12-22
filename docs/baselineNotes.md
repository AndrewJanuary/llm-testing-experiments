# Baseline Experiments
*Date: Dec 2026*

### 🎯 Goals for this section
- [ ] Understand the structure of a raw Anthropic API response
- [ ] Observe output variance at different temperature settings
- [ ] Write first property-based assertions
- [ ] Identify where traditional testing instincts apply vs. where they break

---

### 🔬 Experiment 1: Raw Anthropic API Response

**What I did:**
<!-- Describe the actions you took and API requests made -->
- Sent one request to `claude-opus-4-6` (`max_tokens=200`): "What is the capital of the United Kingdom? Answer in one sentence."
- Ran it in GitHub Actions (run 51095229685, 22 Dec 2026), not locally. It passed in about 25 seconds.

**What came back (first CI run):**
| Field | Value |
|---|---|
| `content` | 1 block, type `text`: "The capital of the United Kingdom is London." |
| `stop_reason` | `end_turn` (finished naturally, not truncated) |
| `stop_details` | `None` (only populated when `stop_reason` is `refusal`) |
| `usage` | 21 input tokens, 12 output tokens; no cache reads or writes |
| `model` | `claude-opus-4-6` (matches the request) |
| Other fields | `service_tier='standard'`, `speed='standard'`, `inference_geo='global'` |

**What surprised me:**
<!-- e.g. the stop_reason field, token counts, content block structure -->

**Tester observations:**
<!-- What would a tester need to check here that a others in the team might miss? -->

---

### 🔬 Experiment 2: Variance at temperature 1.0

**What I did:**
<!-- Same prompt 5 times on claude-haiku-4-5 at temperature=1.0: "Write one sentence describing a rainy day." -->
<!-- The first version asked for "one famous scientist": all 5 runs chose Marie Curie, 4 of them word for word (run 51103753413). -->

**What surprised me:**
<!-- e.g. how many responses were unique, which scientists came up, how much the wording changed -->

**Tester observations:**
<!-- Why would an exact-match assertion fail here? What could be asserted instead? -->

---

### 🔬 Experiment 3: Temperature comparison, 0.0 vs 1.0

**What I did:**
<!-- 5 runs each at temperature=0.0 and 1.0 on claude-haiku-4-5: "Invent a name for a new ice cream flavour. Reply with the name only." -->
<!-- The first version asked for "one word that describes the sky": every run at both temperatures returned "Blue." (run 51103753413). -->

**What surprised me:**
<!-- e.g. was 0.0 fully repeatable? How much did 1.0 vary? -->

**Tester observations:**
<!-- When is low temperature worth using in tests, and what does it not guarantee? Note: newer models reject non-default temperature. -->

---

### 🔬 Experiment 4: Property-based assertions

**What I did:**
<!-- Four checks on claude-opus-4-6: A length within bounds, B valid JSON with name/field keys, C answer not truncated and topic keywords present, D no refusal on a benign prompt -->
<!-- Run 51106543579: Test C's answer was cut off mid-list at max_tokens=100, but the keyword check still passed. Test C now fails if stop_reason is max_tokens, and max_tokens is 400. -->

**What surprised me:**
<!-- e.g. did the JSON come back wrapped in markdown? Which keywords matched? -->

**Tester observations:**
<!-- Which checks are robust to variance, and which could still be flaky? -->
