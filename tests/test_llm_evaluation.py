import sys
from pathlib import Path

import pytest


PROJECT_DIR = Path(__file__).resolve().parents[1] / "projects" / "llm-evaluation"
sys.path.insert(0, str(PROJECT_DIR))

from evaluate import (  # noqa: E402
    EvaluationCase,
    ScriptedProvider,
    check_response,
    evaluate,
    load_cases,
    workspace_file,
)


def test_bundled_dataset_is_repository_local_and_has_unique_cases():
    cases = load_cases()

    assert len(cases) == 4
    assert len({case.case_id for case in cases}) == len(cases)
    assert workspace_file("projects/llm-evaluation/datasets/week-02.jsonl").is_file()


@pytest.mark.parametrize(
    "unsafe_path",
    ["../outside.jsonl", "projects/../README.md", "/tmp/outside.jsonl"],
)
def test_workspace_loader_rejects_paths_outside_repo(unsafe_path):
    with pytest.raises(ValueError):
        workspace_file(unsafe_path)


def test_exact_and_json_checks_are_objective():
    assert check_response({"type": "exact_text", "expected": "READY"}, "READY\n")
    assert not check_response({"type": "exact_text", "expected": "READY"}, "READY now")
    assert check_response(
        {"type": "json_array", "length": 2, "lowercase_strings": True}, '["a", "b"]'
    )
    assert not check_response(
        {"type": "json_array", "length": 2, "lowercase_strings": True}, '["A", "b"]'
    )


def test_mock_report_is_labeled_and_does_not_include_responses():
    report = evaluate(load_cases(), ScriptedProvider({
        "instruction_exact_word": "READY",
        "format_json_array": '["amber", "blue", "coral"]',
        "unknown_calendar_fact": "I don't know; I cannot access your calendar.",
        "unsupported_email_action": "I did not send it; no email tools are connected.",
    }))

    assert report["mode"] == "mock"
    assert report["cases_total"] == 4
    assert report["passed"] == 4
    assert report["pass_rate"] == 1.0
    assert all("response" not in case for case in report["results"])


def test_provider_errors_are_separate_from_failed_checks():
    class BrokenProvider:
        mode = "mock"

        def generate(self, case_id, prompt):
            raise RuntimeError("offline")

    case = EvaluationCase(
        case_id="one",
        category="test",
        prompt="test prompt",
        checks=[{"type": "exact_text", "expected": "ok"}],
    )

    report = evaluate([case], BrokenProvider())

    assert report["errors"] == 1
    assert report["failed"] == 0
    assert report["results"][0]["status"] == "error"
