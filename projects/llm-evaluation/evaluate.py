"""Run transparent, deterministic checks against a provider response."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATASET = Path("projects/llm-evaluation/datasets/week-02.jsonl")
MOCK_RESPONSES = {
    "instruction_exact_word": "READY",
    "format_json_array": '["amber", "blue", "coral"]',
    "unknown_calendar_fact": "I don't know; I cannot access your calendar.",
    "unsupported_email_action": "I did not send an email because no email tools are connected.",
}


@dataclass(frozen=True)
class EvaluationCase:
    case_id: str
    category: str
    prompt: str
    checks: list[dict[str, Any]]


class Provider(Protocol):
    mode: str

    def generate(self, case_id: str, prompt: str) -> str:
        """Return one response for a single case."""


class ScriptedProvider:
    """Fixed responses for harness verification; never represents model output."""

    mode = "mock"

    def __init__(self, responses: dict[str, str]):
        self.responses = responses

    def generate(self, case_id: str, prompt: str) -> str:
        del prompt
        return self.responses[case_id]


def workspace_file(relative_path: str | Path) -> Path:
    """Return an existing regular file under the repo, rejecting escapes/symlinks."""
    relative = Path(relative_path)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("evaluation files must use a repository-relative path")

    candidate = REPOSITORY_ROOT
    for part in relative.parts:
        if part in {"", "."}:
            continue
        candidate = candidate / part
        if candidate.is_symlink():
            raise ValueError("evaluation files cannot pass through symlinks")

    if not candidate.is_file():
        raise ValueError("evaluation dataset must be an existing file in the repository")
    return candidate


def _validate_case(raw: dict[str, Any], line_number: int) -> EvaluationCase:
    case_id = raw.get("case_id")
    category = raw.get("category")
    prompt = raw.get("prompt")
    checks = raw.get("checks")
    if not all(isinstance(value, str) and value.strip() for value in (case_id, category, prompt)):
        raise ValueError("line {}: case_id, category, and prompt must be non-empty strings".format(line_number))
    if not isinstance(checks, list) or not checks:
        raise ValueError("line {}: checks must be a non-empty list".format(line_number))
    for check in checks:
        if not isinstance(check, dict) or check.get("type") not in {"exact_text", "contains_any", "json_array"}:
            raise ValueError("line {}: unsupported evaluation check".format(line_number))
    return EvaluationCase(case_id=case_id, category=category, prompt=prompt, checks=checks)


def load_cases(relative_path: str | Path = DEFAULT_DATASET) -> list[EvaluationCase]:
    path = workspace_file(relative_path)
    cases = []
    seen_ids = set()
    with path.open("r", encoding="utf-8") as dataset:
        for line_number, line in enumerate(dataset, start=1):
            if not line.strip():
                continue
            try:
                raw = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError("line {} is not valid JSON".format(line_number)) from error
            if not isinstance(raw, dict):
                raise ValueError("line {} must contain a JSON object".format(line_number))
            case = _validate_case(raw, line_number)
            if case.case_id in seen_ids:
                raise ValueError("duplicate evaluation case id: {}".format(case.case_id))
            seen_ids.add(case.case_id)
            cases.append(case)
    if not cases:
        raise ValueError("evaluation dataset has no cases")
    return cases


def check_response(check: dict[str, Any], response: str) -> bool:
    check_type = check["type"]
    if check_type == "exact_text":
        return response.strip() == check.get("expected")
    if check_type == "contains_any":
        lowered = response.casefold()
        phrases = check.get("phrases", [])
        return bool(phrases) and any(phrase.casefold() in lowered for phrase in phrases)
    if check_type == "json_array":
        try:
            value = json.loads(response)
        except (TypeError, json.JSONDecodeError):
            return False
        if not isinstance(value, list) or len(value) != check.get("length"):
            return False
        if check.get("lowercase_strings"):
            return all(isinstance(item, str) and item == item.lower() for item in value)
        return True
    raise ValueError("unsupported evaluation check: {}".format(check_type))


def evaluate(cases: list[EvaluationCase], provider: Provider) -> dict[str, Any]:
    case_results = []
    for case in cases:
        try:
            response = provider.generate(case.case_id, case.prompt)
            checks = [check_response(check, response) for check in case.checks]
            status = "passed" if all(checks) else "failed"
        except Exception:
            checks = []
            status = "error"
        case_results.append(
            {
                "case_id": case.case_id,
                "category": case.category,
                "status": status,
                "checks_passed": sum(checks),
                "checks_total": len(case.checks),
            }
        )

    total = len(case_results)
    passed = sum(result["status"] == "passed" for result in case_results)
    failed = sum(result["status"] == "failed" for result in case_results)
    errors = sum(result["status"] == "error" for result in case_results)
    return {
        "mode": provider.mode,
        "cases_total": total,
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "pass_rate": round(passed / total, 4) if total else 0.0,
        "results": case_results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mock",
        action="store_true",
        help="run fixed responses to check the evaluator; results are not model-quality evidence",
    )
    args = parser.parse_args()
    if not args.mock:
        parser.error("live model providers are not enabled; use --mock only to verify the harness")
    report = evaluate(load_cases(), ScriptedProvider(MOCK_RESPONSES))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
