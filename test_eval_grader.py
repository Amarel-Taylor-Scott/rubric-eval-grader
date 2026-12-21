"""
Test suite for Rule-Based Eval Grader.

Tests cover all core functionality using only Python standard library.
Tests work with both pytest and unittest.
"""

import json
import os
import sys
import tempfile
import unittest

# Add the parent directory to the path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from eval_grader import (
    Grader,
    JsonSchemaRule,
    RegexRule,
    RequiredKeywordRule,
    ForbiddenPhraseRule,
    load_rubric,
)


class TestRequiredKeywordRule(unittest.TestCase):
    """Tests for RequiredKeywordRule."""
    
    def test_keyword_present_passes(self):
        """Test that presence of required keyword passes."""
        rule_config = {"type": "required_keyword", "keyword": "hello", "weight": 1.0}
        rule = RequiredKeywordRule(rule_config)
        result = rule.evaluate("hello world")
        assert result["pass"] is True
        assert result["score"] == 1.0
        assert "found" in result["details"]
    
    def test_keyword_absent_fails(self):
        """Test that absence of required keyword fails."""
        rule_config = {"type": "required_keyword", "keyword": "hello", "weight": 1.0}
        rule = RequiredKeywordRule(rule_config)
        result = rule.evaluate("world")
        assert result["pass"] is False
        assert result["score"] == 0.0
        assert "not found" in result["details"]
    
    def test_keyword_case_insensitive(self):
        """Test that keyword matching is case-insensitive."""
        rule_config = {"type": "required_keyword", "keyword": "HELLO", "weight": 1.0}
        rule = RequiredKeywordRule(rule_config)
        result = rule.evaluate("Hello there")
        assert result["pass"] is True
    
    def test_multiple_keywords(self):
        """Test evaluation with multiple required keyword rules."""
        rubric = {
            "rules": [
                {"type": "required_keyword", "keyword": "hello", "weight": 1.0},
                {"type": "required_keyword", "keyword": "world", "weight": 1.0},
            ]
        }
        grader = Grader(rubric)
        result = grader.evaluate({"text": "hello world"})
        assert result["pass"] is True
        assert result["score"] == 2.0
    
    def test_missing_keyword_fails_all(self):
        """Test that missing any required keyword causes failure."""
        rubric = {
            "rules": [
                {"type": "required_keyword", "keyword": "hello", "weight": 1.0},
                {"type": "required_keyword", "keyword": "world", "weight": 1.0},
            ]
        }
        grader = Grader(rubric)
        result = grader.evaluate({"text": "hello there"})
        assert result["pass"] is False
        assert result["score"] == 1.0


class TestForbiddenPhraseRule(unittest.TestCase):
    """Tests for ForbiddenPhraseRule."""
    
    def test_no_forbidden_phrase_passes(self):
        """Test that absence of forbidden phrase passes."""
        rule_config = {"type": "forbidden_phrase", "phrase": "bad", "weight": 1.0}
        rule = ForbiddenPhraseRule(rule_config)
        result = rule.evaluate("good phrase")
        assert result["pass"] is True
        assert result["score"] == 1.0
    
    def test_forbidden_phrase_present_fails(self):
        """Test that presence of forbidden phrase fails."""
        rule_config = {"type": "forbidden_phrase", "phrase": "bad", "weight": 1.0}
        rule = ForbiddenPhraseRule(rule_config)
        result = rule.evaluate("bad phrase")
        assert result["pass"] is False
        assert result["score"] == 0.0
    
    def test_forbidden_phrase_case_insensitive(self):
        """Test that forbidden phrase matching is case-insensitive."""
        rule_config = {"type": "forbidden_phrase", "phrase": "BAD", "weight": 1.0}
        rule = ForbiddenPhraseRule(rule_config)
        result = rule.evaluate("This is bad")
        assert result["pass"] is False


class TestRegexRule(unittest.TestCase):
    """Tests for RegexRule."""
    
    def test_pattern_matches_passes(self):
        """Test that matching regex pattern passes."""
        rule_config = {"type": "regex", "pattern": r"\d+", "weight": 1.0}
        rule = RegexRule(rule_config)
        result = rule.evaluate("Answer: 42")
        assert result["pass"] is True
        assert result["score"] == 1.0
    
    def test_pattern_no_match_fails(self):
        """Test that non-matching regex pattern fails."""
        rule_config = {"type": "regex", "pattern": r"\d+", "weight": 1.0}
        rule = RegexRule(rule_config)
        result = rule.evaluate("No numbers here")
        assert result["pass"] is False
        assert result["score"] == 0.0
    
    def test_custom_pattern(self):
        """Test with a custom regex pattern."""
        rule_config = {"type": "regex", "pattern": r"^[A-Z]", "weight": 0.5}
        rule = RegexRule(rule_config)
        result = rule.evaluate("Capital letter")
        assert result["pass"] is True
        assert result["score"] == 0.5


class TestJsonSchemaRule(unittest.TestCase):
    """Tests for JsonSchemaRule."""
    
    def test_valid_schema_passes(self):
        """Test that valid JSON against schema passes."""
        schema = {
            "type": "object",
            "required": ["answer"],
            "properties": {
                "answer": {"type": "string"}
            }
        }
        rule_config = {"type": "json_schema", "schema": schema, "weight": 1.0}
        rule = JsonSchemaRule(rule_config)
        result = rule.evaluate('{"answer": "test"}')
        assert result["pass"] is True
        assert result["score"] == 1.0
    
    def test_invalid_schema_fails(self):
        """Test that invalid JSON against schema fails."""
        schema = {
            "type": "object",
            "required": ["answer", "confidence"],
            "properties": {
                "answer": {"type": "string"},
                "confidence": {"type": "number"}
            }
        }
        rule_config = {"type": "json_schema", "schema": schema, "weight": 1.0}
        rule = JsonSchemaRule(rule_config)
        result = rule.evaluate('{"answer": "test"}')
        assert result["pass"] is False
        assert result["score"] == 0.0
    
    def test_malformed_json(self):
        """Test handling of malformed JSON."""
        schema = {"type": "object", "required": ["answer"]}
        rule_config = {"type": "json_schema", "schema": schema, "weight": 1.0}
        rule = JsonSchemaRule(rule_config)
        result = rule.evaluate('not valid json')
        assert result["pass"] is False
        assert result["score"] == 0.0
        assert "Invalid JSON" in result["details"]
    
    def test_json_data_parameter(self):
        """Test that pre-parsed JSON data can be passed."""
        schema = {
            "type": "object",
            "required": ["answer"],
            "properties": {
                "answer": {"type": "string"}
            }
        }
        rule_config = {"type": "json_schema", "schema": schema, "weight": 1.0}
        rule = JsonSchemaRule(rule_config)
        data = {"answer": "from dict"}
        result = rule.evaluate('garbage', json_data=data)
        assert result["pass"] is True


class TestGrader(unittest.TestCase):
    """Tests for Grader class."""
    
    def test_evaluate_single_sample(self):
        """Test evaluating a single sample."""
        rubric = {
            "rules": [
                {"type": "required_keyword", "keyword": "test", "weight": 1.0},
                {"type": "regex", "pattern": r"\d+", "weight": 1.0},
            ]
        }
        grader = Grader(rubric)
        result = grader.evaluate({"id": "sample1", "text": "test 123"})
        assert result["id"] == "sample1"
        assert result["pass"] is True
        assert result["score"] == 2.0
        assert result["max_score"] == 2.0
        assert len(result["breakdown"]) == 2
    
    def test_evaluate_all_samples(self):
        """Test evaluating multiple samples."""
        rubric = {
            "rules": [
                {"type": "required_keyword", "keyword": "test", "weight": 1.0},
            ]
        }
        grader = Grader(rubric)
        samples = [
            {"id": "1", "text": "test pass"},
            {"id": "2", "text": "fail"},
        ]
        results = grader.evaluate_all(samples)
        assert len(results) == 2
        assert results[0]["pass"] is True
        assert results[1]["pass"] is False
    
    def test_generate_report(self):
        """Test report generation."""
        rubric = {
            "rules": [
                {"type": "required_keyword", "keyword": "test", "weight": 1.0},
            ]
        }
        grader = Grader(rubric)
        samples = [
            {"id": "1", "text": "test pass"},
            {"id": "2", "text": "test pass"},
            {"id": "3", "text": "fail"},
        ]
        results = grader.evaluate_all(samples)
        report = grader.generate_report(results)
        
        assert "Total: 3" in report
        assert "Pass: 2" in report
        assert "Fail: 1" in report
        assert "(66.7%)" in report


class TestIntegration(unittest.TestCase):
    """Integration tests covering full workflows."""
    
    def test_full_workflow(self):
        """Test the full workflow from rubric to report."""
        rubric = {
            "rules": [
                {"type": "required_keyword", "keyword": "solution", "weight": 1.0},
                {"type": "forbidden_phrase", "phrase": "I don't know", "weight": 1.0},
                {"type": "regex", "pattern": r"\d+", "weight": 0.5},
            ]
        }
        grader = Grader(rubric)
        samples = [
            {"id": "1", "text": "Here is a solution. Answer: 42"},
            {"id": "2", "text": "I don't know the answer"},
            {"id": "3", "text": '{"answer": "test"}'},
        ]
        results = grader.evaluate_all(samples)
        report = grader.generate_report(results)
        
        # Sample 1: should pass all (solution + number, no forbidden phrase)
        assert results[0]["pass"] is True
        assert results[0]["score"] == 2.5
        
        # Sample 2: fails forbidden phrase (no solution, no number either)
        assert results[1]["pass"] is False
        assert results[1]["score"] == 0.0
        
        # Sample 3: fails required_keyword, passes forbidden (no "I don't know"), fails regex
        assert results[2]["pass"] is False
        assert results[2]["score"] == 1.0  # forbidden_phrase passes, others fail
    
    def test_json_schema_integration(self):
        """Test JSON schema validation in full workflow."""
        rubric = {
            "rules": [
                {"type": "json_schema", "schema": {
                    "type": "object",
                    "required": ["answer", "confidence"],
                    "properties": {
                        "answer": {"type": "string"},
                        "confidence": {"type": "number", "minimum": 0, "maximum": 1}
                    }
                }, "weight": 1.0}
            ]
        }
        grader = Grader(rubric)
        samples = [
            {"id": "1", "text": '{"answer": "test", "confidence": 0.8}'},
            {"id": "2", "text": '{"answer": "test"}'},  # missing confidence
        ]
        results = grader.evaluate_all(samples)
        
        assert results[0]["pass"] is True
        assert results[1]["pass"] is False


class TestLoadRubric(unittest.TestCase):
    """Tests for load_rubric function."""
    
    def test_load_from_file(self):
        """Test loading rubric from a file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("rules:\n")
            f.write("- type: required_keyword\n")
            f.write("  keyword: test\n")
            f.write("  weight: 1.0\n")
            temp_path = f.name
        
        try:
            rubric = load_rubric(temp_path)
            assert "rules" in rubric
            assert len(rubric["rules"]) == 1
            assert rubric["rules"][0]["type"] == "required_keyword"
            assert rubric["rules"][0]["keyword"] == "test"
        finally:
            os.unlink(temp_path)
    
    def test_empty_rubric(self):
        """Test loading an empty rubric."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("rules: []\n")
            temp_path = f.name
        
        try:
            rubric = load_rubric(temp_path)
            assert rubric["rules"] == []
        finally:
            os.unlink(temp_path)


class TestEdgeCases(unittest.TestCase):
    """Tests for edge cases and error handling."""
    
    def test_empty_text(self):
        """Test evaluation with empty text."""
        rubric = {
            "rules": [
                {"type": "required_keyword", "keyword": "test", "weight": 1.0},
            ]
        }
        grader = Grader(rubric)
        result = grader.evaluate({"text": ""})
        assert result["pass"] is False
        assert result["score"] == 0.0
    
    def test_no_rules(self):
        """Test grader with no rules."""
        grader = Grader({"rules": []})
        result = grader.evaluate({"text": "anything"})
        assert result["pass"] is True  # No rules means trivially passes
        assert result["score"] == 0.0
        assert result["max_score"] == 0.0
    
    def test_sample_without_id(self):
        """Test sample without id field."""
        rubric = {
            "rules": [
                {"type": "required_keyword", "keyword": "test", "weight": 1.0},
            ]
        }
        grader = Grader(rubric)
        result = grader.evaluate({"text": "test"})
        assert result["id"] == "unnamed"
    
    def test_weighted_rules(self):
        """Test that weights are applied correctly."""
        rubric = {
            "rules": [
                {"type": "required_keyword", "keyword": "a", "weight": 2.0},
                {"type": "required_keyword", "keyword": "b", "weight": 3.0},
            ]
        }
        grader = Grader(rubric)
        result = grader.evaluate({"text": "a"})
        assert result["score"] == 2.0
        assert result["max_score"] == 5.0


class TestDocsAndHygiene(unittest.TestCase):
    """Verify repository docs, ecosystem links, and copy hygiene."""

    def test_docs_and_hygiene(self):
        from pathlib import Path
        import re

        root = Path(__file__).resolve().parent
        docs = {
            name: (root / name).read_text(encoding="utf-8")
            for name in ("README.md", "SKILL.md", "llms.txt", "ATTRIBUTION_AND_PRIOR_ART.md")
        }
        for url in (
            "https://github.com/Amarel-Taylor-Scott/org-brain-generator",
            "https://amarel-taylor-scott.github.io/playgrounds/",
            "https://teleionlabs.com/grader",
            "https://teleionlabs.com/pricing",
        ):
            self.assertIn(url, docs["README.md"])

        self.assertTrue(docs["SKILL.md"].startswith("---\nname: rubric-eval-grader\n"))
        self.assertIn("[ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)", docs["llms.txt"])
        self.assertIn("Jonsson", docs["ATTRIBUTION_AND_PRIOR_ART.md"])

        banned_re = re.compile(
            bytes.fromhex(
                "5c6272756c65626f6f5b6b745d5b612d7a5f5d2a7c5c6272756c655b2d5f205d7061636b733f5c62"
                "7c5c62617070726f7665645c732b283f3a6974656d733f7c72756c65733f7c7265636f7264733f7c"
                "636f6e74726f6c733f7c706f6c6963283f3a797c696573297c736f75726365733f7c616e73776572"
                "733f7c66656564295c627c5c626163746976655c732b76657269666965645c732b72756c65733f5c62"
            ).decode("utf-8"),
            re.IGNORECASE,
        )
        for name, content in docs.items():
            self.assertNotIn("\u2014", content, f"em-dash in {name}")
            self.assertIsNone(banned_re.search(content), f"banned phrase in {name}")


if __name__ == "__main__":
    # Run all tests
    import unittest
    unittest.main()
