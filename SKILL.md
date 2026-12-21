---
name: rubric-eval-grader
description: Pure-stdlib declarative rubric evaluation library for scoring LLM and agent outputs across weighted keyword, forbidden-phrase, regex, and JSON Schema criteria with continuous 0-100 Analog Confidence calibration.
---

# rubric-eval-grader

Evaluate single or batch model outputs against declarative weighted criteria (`required_keyword`, `forbidden_phrase`, `regex`, `json_schema`) using zero external dependencies.

## Python Quickstart

```python
from eval_grader import Grader, load_rubric

rubric = {
    "rules": [
        {"type": "required_keyword", "keyword": "mitigation", "weight": 2.0},
        {"type": "forbidden_phrase", "phrase": "unverified guess", "weight": 1.5},
        {"type": "regex", "pattern": r"\b\d{1,3}\b", "weight": 0.5},
    ]
}
grader = Grader(rubric)
result = grader.evaluate({"id": "draft_1", "text": "Mitigation confidence score: 88"})
analog_score = round(100.0 * result["score"] / result["max_score"], 1)
```

## Continuous 0-100 Analog Confidence & Signal Strength Calibration

- Use weighted criterion sums (`100.0 * result["score"] / result["max_score"]`) to emit continuous `0-100` Analog Confidence and Signal Strength scores instead of relying solely on coarse binary pass/fail thresholds.
- When evaluating multiple candidate responses or organizational context drafts against the same declarative rubric, spread across per-criterion breakdowns quantifies continuous `0-100` Epistemic Contention and highlights exact criteria requiring human or upstream evidence review.

## Guardrails

- Keep runtime strictly pure Python standard library (`re`, `json`, `typing`) with deterministic scoring and zero network or local-daemon calls.
- Run both `python3 -m pytest -q` and `python3 -m unittest discover` after editing `eval_grader/__init__.py` or rubric test suites.
