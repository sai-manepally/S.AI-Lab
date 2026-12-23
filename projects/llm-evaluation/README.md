# LLM Quality Evaluation Framework

## Week 2 slice

This repository-local harness loads a small JSONL suite and checks provider responses with deterministic rules: exact text, phrase presence, and JSON-array shape. It reports passed, failed, and errored cases separately. It does not claim semantic correctness from those checks.

The current `--mock` mode uses fixed scripted responses to verify the harness only. Its pass rate is **not** a model score and must not be presented as one. No live model provider is included because the current filesystem policy does not authorize use of the Ollama model stored outside this repository.

## Run the harness smoke check

From the repository root:

```bash
.venv/bin/python projects/llm-evaluation/evaluate.py --mock
```

The report identifies itself with `"mode": "mock"`. Response text is not included in the report.

## Tests

```bash
.venv/bin/python -m pytest -q
```

Tests cover dataset loading and path containment, objective check behavior, mock report labeling, and provider-error handling.

## Filesystem boundary

Dataset paths must be relative to the repository root. Absolute paths, parent traversal, and symlinks are rejected. The evaluator prints results to stdout and does not write reports or prompts to disk.

## Current limits

- `contains_any` is a phrase heuristic. It can miss valid paraphrases and accept a phrase used in the wrong context.
- Exact-text and JSON-format checks test those properties only.
- Four generic cases do not constitute broad model-quality evidence.
- A live local provider and baseline remain pending an explicit exception for Ollama's model storage outside the repository, or an authorized in-repository model setup.
