# Rule-Based Eval Grader

A small, self-contained Python library for applying declarative rubrics to model outputs and generating pass-rate reports.

## Overview

This project allows you to:
- Define evaluation rules using a declarative YAML/JSON-like format
- Check for required keywords
- Detect forbidden phrases
- Apply regex patterns
- Validate JSON schema
- Generate pass-rate reports and per-sample breakdowns

## Features

- **Zero dependencies** - Uses only Python standard library
- **Declarative rubrics** - Simple YAML/JSON configuration
- **Flexible rules** - Support for keywords, forbidden phrases, regex, and JSON schema
- **Report generation** - Pass rates and detailed per-sample results

## Installation

No installation required — pure standard library (Python 3.9+). Clone and import:

```bash
git clone https://github.com/Amarel-Taylor-Scott/rubric-eval-grader.git
cd rubric-eval-grader
```

## Quick Start

### 1. Define a Rubric

Create a rubric file (e.g., `rubric.yaml`):

```yaml
rules:
  - type: required_keyword
    keyword: "solution"
    weight: 1.0
  - type: forbidden_phrase
    phrase: "I don't know"
    weight: 1.0
  - type: regex
    pattern: "\\d+"
    weight: 0.5
  - type: json_schema
    schema:
      type: object
      required: ["answer"]
      properties:
        answer:
          type: string
    weight: 1.0
```

### 2. Evaluate Outputs

```python
from eval_grader import Grader, load_rubric

# Load your rubric
rubric = load_rubric("rubric.yaml")

# Create grader
grader = Grader(rubric)

# Evaluate sample outputs
outputs = [
    {"id": "sample1", "text": "Here is a solution to the problem. Answer: 42"},
    {"id": "sample2", "text": "I don't know the answer"},
    {"id": "sample3", "text": '{"answer": "The result is 100"}'},
]

results = grader.evaluate_all(outputs)

# Print results
for result in results:
    print(f"{result['id']}: {'PASS' if result['pass'] else 'FAIL'}")
    print(f"  Score: {result['score']}/{result['max_score']}")
    print(f"  Breakdown: {result['breakdown']}")
```

### 3. Generate Report

```python
report = grader.generate_report(results)
print(report)
# Output:
# Eval Report
# ===========
# Total: 3
# Pass: 2 (66.7%)
# Fail: 1 (33.3%)
```

## Rubric Format

Each rule has a `type` and specific parameters:

### Required Keyword
```yaml
- type: required_keyword
  keyword: "important"
  weight: 1.0
```

### Forbidden Phrase
```yaml
- type: forbidden_phrase
  phrase: "I can't"
  weight: 1.0
```

### Regex Pattern
```yaml
- type: regex
  pattern: "\\d+"
  weight: 0.5
```

### JSON Schema
```yaml
- type: json_schema
  schema:
    type: object
    required: ["answer", "confidence"]
    properties:
      answer:
        type: string
      confidence:
        type: number
        minimum: 0
        maximum: 1
  weight: 1.0
```

## API Reference

### Grader Class

```python
class Grader:
    def __init__(self, rubric: dict):
        """Initialize with a rubric configuration."""
    
    def evaluate(self, sample: dict) -> dict:
        """Evaluate a single sample. Returns result dict."""
    
    def evaluate_all(self, samples: list) -> list:
        """Evaluate multiple samples. Returns list of results."""
    
    def generate_report(self, results: list) -> str:
        """Generate a summary report from results."""
```

### Result Format

Each result contains:
- `id`: Sample identifier
- `pass`: Boolean indicating if the sample passed all rules
- `score`: Total score earned
- `max_score`: Maximum possible score
- `breakdown`: List of per-rule results with details

## Testing

```bash
# Run with pytest
python3 -m pytest -q

# Run with unittest
python3 -m unittest discover
```

## License

MIT License
