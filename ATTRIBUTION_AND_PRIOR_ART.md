# Attribution and Prior Art

`rubric-eval-grader` (`eval_grader`) is a clean-room, zero-dependency Python standard-library implementation released under the [MIT License](LICENSE). No third-party source code is copied or vendored.

## Foundational Concepts and Literature

1. **Analytic Scoring Rubrics and Multi-Criterion Assessment:**
   - Anders Jonsson and Gunilla Svingby, *"The use of scoring rubrics: Reliability, validity and educational consequences"*, *Educational Research Review*, 2(2), 130-144 (2007).
   - Susan M. Brookhart, *How to Create and Use Rubrics for Formative Assessment and Grading*, ASCD (2013).
2. **Declarative Structural Validation (JSON Schema):**
   Structural output checks in `JsonSchemaRule` follow the core type, `required`, `properties`, and numeric bound (`minimum`, `maximum`) semantics standardized by the IETF JSON Schema specifications (Wright, Andrews, Hutton, & Dennis).
3. **Deterministic Programmatic Grading for Language Models:**
   Rule-weighted lexical, regular-expression, and schema checks provide reproducible, zero-variance baselines for automated model evaluation pipelines and continuous `0-100` Analog Confidence calibration without stochastic judge drift.

## Clean-Room Implementation Scope

All rubric parsers, criterion evaluators, score aggregators, report formatters (`eval_grader/__init__.py`), runnable examples (`example_usage.py`), and unit tests (`test_eval_grader.py`) were authored from scratch using only the Python standard library.
