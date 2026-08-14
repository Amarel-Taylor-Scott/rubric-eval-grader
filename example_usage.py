"""
Example usage of the Rule-Based Eval Grader.

This script demonstrates various ways to use the grader with different rubric configurations.
"""

import json
from eval_grader import Grader, load_rubric


def example_basic_usage():
    """Basic usage with simple rules."""
    print("=== Basic Usage Example ===\n")
    
    # Define a rubric programmatically
    rubric = {
        "rules": [
            {
                "type": "required_keyword",
                "keyword": "solution",
                "weight": 1.0,
                "name": "has_solution_keyword"
            },
            {
                "type": "forbidden_phrase",
                "phrase": "I don't know",
                "weight": 1.0,
                "name": "no_iknow"
            },
            {
                "type": "regex",
                "pattern": r"\d+",
                "weight": 0.5,
                "name": "has_number"
            }
        ]
    }
    
    # Create grader
    grader = Grader(rubric)
    
    # Evaluate some model outputs
    samples = [
        {"id": "sample1", "text": "Here is my solution. The answer is 42."},
        {"id": "sample2", "text": "I don't know the answer to this."},
        {"id": "sample3", "text": "Answer: The result is 100"},
    ]
    
    results = grader.evaluate_all(samples)
    
    for result in results:
        print(f"Sample {result['id']}: {'PASS' if result['pass'] else 'FAIL'}")
        print(f"  Score: {result['score']}/{result['max_score']}")
        for rule_result in result['breakdown']:
            status = "✓" if rule_result['pass'] else "✗"
            print(f"    {status} {rule_result['type']}: {rule_result['details']}")
        print()


def example_json_schema():
    """Example with JSON schema validation."""
    print("=== JSON Schema Validation Example ===\n")
    
    rubric = {
        "rules": [
            {
                "type": "json_schema",
                "schema": {
                    "type": "object",
                    "required": ["answer", "confidence"],
                    "properties": {
                        "answer": {"type": "string"},
                        "confidence": {"type": "number", "minimum": 0, "maximum": 1}
                    }
                },
                "weight": 1.0,
                "name": "valid_response"
            }
        ]
    }
    
    grader = Grader(rubric)
    
    samples = [
        {"id": "json1", "json": {"answer": "The capital is Paris", "confidence": 0.95}},
        {"id": "json2", "json": {"answer": "Maybe", "confidence": 0.5}},
        {"id": "json3", "json": {"answer": "Unknown"}},  # missing confidence
    ]
    
    results = grader.evaluate_all(samples)
    
    for result in results:
        print(f"Sample {result['id']}: {'PASS' if result['pass'] else 'FAIL'}")
        print(f"  Score: {result['score']}/{result['max_score']}")
        if not result['pass']:
            for rule in result['breakdown']:
                if not rule['pass']:
                    print(f"  Failed: {rule['details']}")
        print()


def example_report_generation():
    """Example generating a summary report."""
    print("=== Report Generation Example ===\n")
    
    rubric = {
        "rules": [
            {"type": "required_keyword", "keyword": "solution", "weight": 1.0},
            {"type": "regex", "pattern": r"\d+", "weight": 1.0},
            {"type": "forbidden_phrase", "phrase": "error", "weight": 1.0},
        ]
    }
    
    grader = Grader(rubric)
    
    samples = [
        {"id": "s1", "text": "solution: Answer is 100"},
        {"id": "s2", "text": "no solution here"},
        {"id": "s3", "text": "Answer is 42"},
        {"id": "s4", "text": "Error in solution: Answer is 99"},
    ]
    
    results = grader.evaluate_all(samples)
    report = grader.generate_report(results)
    
    print(report)
    print()
    
    # Detailed breakdown
    print("Detailed Results:")
    for result in results:
        print(f"  {result['id']}: {result['score']}/{result['max_score']} {'(PASS)' if result['pass'] else '(FAIL)'}")
    print()


def example_yaml_rubric():
    """Example with YAML-style rubric file."""
    print("=== YAML Rubric Example ===\n")
    
    # Create a temporary rubric file
    rubric_content = """rules:
  - type: required_keyword
    keyword: "important"
    weight: 1.0
    name: "check_important"
  - type: forbidden_phrase
    phrase: "unknown"
    weight: 1.0
    name: "no_unknown"
  - type: regex
    pattern: "[A-Z]"
    weight: 0.5
    name: "has_capital"
"""
    
    with open("rubric_example.yaml", "w") as f:
        f.write(rubric_content)
    
    print("Created rubric_example.yaml")
    
    # Load and use the rubric
    rubric = load_rubric("rubric_example.yaml")
    grader = Grader(rubric)
    
    samples = [
        {"id": "1", "text": "This is important. Answer: 42"},
        {"id": "2", "text": "This is unknown"},
    ]
    
    results = grader.evaluate_all(samples)
    
    for result in results:
        print(f"Sample {result['id']}: {'PASS' if result['pass'] else 'FAIL'}")
        for rule in result['breakdown']:
            status = "✓" if rule['pass'] else "✗"
            print(f"  {status} {rule['rule']}: {rule['details']}")
    print()
    
    # Clean up
    import os
    os.remove("rubric_example.yaml")


if __name__ == "__main__":
    example_basic_usage()
    example_json_schema()
    example_report_generation()
    example_yaml_rubric()
    
    print("All examples completed!")
