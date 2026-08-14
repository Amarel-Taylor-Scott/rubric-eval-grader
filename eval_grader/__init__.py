"""
Rule-Based Eval Grader - Core module

A self-contained library for applying declarative rubrics to model outputs.
Uses only Python standard library.
"""

import re
import json
from typing import Any, Dict, List, Optional


class Rule:
    """Base class for evaluation rules."""
    
    def __init__(self, rule_config: Dict[str, Any]):
        self.weight = rule_config.get("weight", 1.0)
        self.name = rule_config.get("name", self.__class__.__name__)
    
    def evaluate(self, text: str, json_data: Optional[Dict] = None) -> Dict[str, Any]:
        """Evaluate the rule against input. Must be implemented by subclasses."""
        raise NotImplementedError
    
    def get_max_score(self) -> float:
        """Return the maximum score for this rule."""
        return self.weight


class RequiredKeywordRule(Rule):
    """Check if required keywords are present in the text."""
    
    def __init__(self, rule_config: Dict[str, Any]):
        super().__init__(rule_config)
        self.keyword = rule_config["keyword"].lower()
    
    def evaluate(self, text: str, json_data: Optional[Dict] = None) -> Dict[str, Any]:
        text_lower = text.lower()
        present = self.keyword in text_lower
        return {
            "rule": self.name,
            "type": "required_keyword",
            "keyword": self.keyword,
            "pass": present,
            "score": self.weight if present else 0.0,
            "details": f"Keyword '{self.keyword}' {'found' if present else 'not found'}"
        }


class ForbiddenPhraseRule(Rule):
    """Check if forbidden phrases are absent from the text."""
    
    def __init__(self, rule_config: Dict[str, Any]):
        super().__init__(rule_config)
        self.phrase = rule_config["phrase"].lower()
    
    def evaluate(self, text: str, json_data: Optional[Dict] = None) -> Dict[str, Any]:
        text_lower = text.lower()
        absent = self.phrase not in text_lower
        return {
            "rule": self.name,
            "type": "forbidden_phrase",
            "phrase": self.phrase,
            "pass": absent,
            "score": self.weight if absent else 0.0,
            "details": f"Forbidden phrase '{self.phrase}' {'not found' if absent else 'found'}"
        }


class RegexRule(Rule):
    """Check if a regex pattern matches in the text."""
    
    def __init__(self, rule_config: Dict[str, Any]):
        super().__init__(rule_config)
        self.pattern = rule_config["pattern"]
        self._compiled = re.compile(self.pattern)
    
    def evaluate(self, text: str, json_data: Optional[Dict] = None) -> Dict[str, Any]:
        matches = bool(self._compiled.search(text))
        return {
            "rule": self.name,
            "type": "regex",
            "pattern": self.pattern,
            "pass": matches,
            "score": self.weight if matches else 0.0,
            "details": f"Pattern '{self.pattern}' {'matched' if matches else 'did not match'}"
        }


class JsonSchemaRule(Rule):
    """Validate JSON data against a schema."""
    
    def __init__(self, rule_config: Dict[str, Any]):
        super().__init__(rule_config)
        self.schema = rule_config["schema"]
    
    def _validate_type(self, value: Any, type_def: Any) -> bool:
        """Validate a value against a type definition."""
        if isinstance(type_def, dict):
            if type_def.get("type") == "object":
                return self._validate_object(value, type_def)
            elif type_def.get("type") == "string":
                return isinstance(value, str)
            elif type_def.get("type") == "number":
                return isinstance(value, (int, float)) and not isinstance(value, bool)
            elif type_def.get("type") == "integer":
                return isinstance(value, int) and not isinstance(value, bool)
            elif type_def.get("type") == "boolean":
                return isinstance(value, bool)
            elif type_def.get("type") == "array":
                return isinstance(value, list)
            elif type_def.get("type") == "null":
                return value is None
        elif type_def == "string":
            return isinstance(value, str)
        elif type_def == "number":
            return isinstance(value, (int, float)) and not isinstance(value, bool)
        elif type_def == "integer":
            return isinstance(value, int) and not isinstance(value, bool)
        elif type_def == "boolean":
            return isinstance(value, bool)
        elif type_def == "null":
            return value is None
        return False
    
    def _validate_object(self, value: Any, schema: Dict[str, Any]) -> bool:
        """Validate an object against schema properties."""
        if not isinstance(value, dict):
            return False
        
        # Check required properties
        required = schema.get("required", [])
        for req in required:
            if req not in value:
                return False
        
        # Check properties
        properties = schema.get("properties", {})
        for key, prop_schema in properties.items():
            if key in value:
                if not self._validate_type(value[key], prop_schema):
                    return False
        
        # Check additional constraints
        for key, prop_schema in properties.items():
            if key in value:
                val = value[key]
                if isinstance(prop_schema, dict):
                    if "minimum" in prop_schema and isinstance(val, (int, float)):
                        if val < prop_schema["minimum"]:
                            return False
                    if "maximum" in prop_schema and isinstance(val, (int, float)):
                        if val > prop_schema["maximum"]:
                            return False
        
        return True
    
    def evaluate(self, text: str, json_data: Optional[Dict] = None) -> Dict[str, Any]:
        # Use provided JSON data, or try to parse from text
        data = json_data
        if data is None:
            try:
                data = json.loads(text)
            except (json.JSONDecodeError, TypeError):
                return {
                    "rule": self.name,
                    "type": "json_schema",
                    "pass": False,
                    "score": 0.0,
                    "details": "Invalid JSON in input"
                }
        
        pass_result = self._validate_object(data, self.schema)
        
        return {
            "rule": self.name,
            "type": "json_schema",
            "pass": pass_result,
            "score": self.weight if pass_result else 0.0,
            "details": f"JSON {'valid' if pass_result else 'invalid'} against schema"
        }


class Grader:
    """Main grader class that applies rules to model outputs."""
    
    def __init__(self, rubric: Dict[str, Any]):
        """
        Initialize the grader with a rubric configuration.
        
        Args:
            rubric: Dictionary containing rules configuration.
                   Expected format: {"rules": [rule1, rule2, ...]}
        """
        self.rules: List[Rule] = []
        self._build_rules(rubric.get("rules", []))
    
    def _build_rules(self, rules_config: List[Dict[str, Any]]) -> None:
        """Build rule objects from configuration."""
        rule_map = {
            "required_keyword": RequiredKeywordRule,
            "forbidden_phrase": ForbiddenPhraseRule,
            "regex": RegexRule,
            "json_schema": JsonSchemaRule,
        }
        
        for i, rule_config in enumerate(rules_config):
            rule_type = rule_config.get("type", f"unknown_{i}")
            rule_class = rule_map.get(rule_type, Rule)
            
            # Assign name if not present
            if "name" not in rule_config:
                rule_config["name"] = f"rule_{i}"
            
            rule = rule_class(rule_config)
            self.rules.append(rule)
    
    def evaluate(self, sample: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a single sample against all rules.
        
        Args:
            sample: Dictionary with at least 'text' key. May have 'json' key
                   for pre-parsed JSON data.
        
        Returns:
            Result dictionary with id, pass status, score, max_score, and breakdown.
        """
        text = sample.get("text", "")
        json_data = sample.get("json")
        sample_id = sample.get("id", "unnamed")
        
        breakdown = []
        total_score = 0.0
        max_score = 0.0
        
        for rule in self.rules:
            result = rule.evaluate(text, json_data)
            breakdown.append(result)
            total_score += result["score"]
            max_score += rule.get_max_score()
        
        return {
            "id": sample_id,
            "pass": all(r["pass"] for r in breakdown),
            "score": total_score,
            "max_score": max_score,
            "breakdown": breakdown
        }
    
    def evaluate_all(self, samples: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Evaluate multiple samples.
        
        Args:
            samples: List of sample dictionaries.
        
        Returns:
            List of result dictionaries.
        """
        return [self.evaluate(sample) for sample in samples]
    
    def generate_report(self, results: List[Dict[str, Any]]) -> str:
        """
        Generate a summary report from evaluation results.
        
        Args:
            results: List of result dictionaries from evaluate_all().
        
        Returns:
            Formatted string report.
        """
        total = len(results)
        passed = sum(1 for r in results if r["pass"])
        failed = total - passed
        
        pass_rate = (passed / total * 100) if total > 0 else 0.0
        fail_rate = (failed / total * 100) if total > 0 else 0.0
        
        lines = [
            "Eval Report",
            "============",
            f"Total: {total}",
            f"Pass: {passed} ({pass_rate:.1f}%)",
            f"Fail: {failed} ({fail_rate:.1f}%)",
        ]
        
        return "\n".join(lines)


def load_rubric(file_path: str) -> Dict[str, Any]:
    """
    Load a rubric from a YAML file (simple format without external dependencies).
    
    This is a basic YAML parser for the rubric format. For complex YAML,
    consider using PyYAML, but this function handles the core use cases.
    
    Args:
        file_path: Path to the rubric file.
    
    Returns:
        Parsed rubric dictionary.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    return _parse_rubric(content)


def _parse_rubric(content: str) -> Dict[str, Any]:
    """
    Parse rubric content (basic YAML-like format).
    
    This is a simple parser for the specific rubric format.
    """
    lines = content.split("\n")
    rules = []
    current_rule = {}
    in_rules = False
    in_rule = False
    indent_level = 0
    
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        
        if stripped == "rules:":
            in_rules = True
            i += 1
            continue
        
        if in_rules and stripped.startswith("- type:"):
            if current_rule:
                rules.append(current_rule)
            current_rule = {"type": stripped.split(":", 1)[1].strip()}
            in_rule = True
            i += 1
            continue
        
        if in_rule and ":" in stripped and not stripped.startswith("-"):
            key, value = stripped.split(":", 1)
            key = key.strip()
            value = value.strip()
            
            # Handle different value types
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            elif value.startswith("'") and value.endswith("'"):
                value = value[1:-1]
            else:
                try:
                    if "." in value:
                        value = float(value)
                    else:
                        value = int(value)
                except ValueError:
                    pass
            
            current_rule[key] = value
        
        i += 1
    
    if current_rule:
        rules.append(current_rule)
    
    return {"rules": rules}
