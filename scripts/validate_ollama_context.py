"""Check the context actually allocated by a locally loaded Ollama model."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys


def _columns(line: str) -> list[str]:
    return re.split(r"\s{2,}", line.strip())


def parse_ollama_ps(output: str, model_name: str) -> dict[str, str | int] | None:
    """Parse one model row from `ollama ps`; return None when it is not loaded."""
    lines = [line for line in output.splitlines() if line.strip()]
    if not lines:
        return None

    headers = _columns(lines[0])
    required = ("NAME", "SIZE", "PROCESSOR", "CONTEXT", "RUNNER")
    if any(header not in headers for header in required):
        raise ValueError("unrecognized `ollama ps` table header")

    for line in lines[1:]:
        values = _columns(line)
        if len(values) != len(headers):
            continue
        row = dict(zip(headers, values))
        if row["NAME"] == model_name:
            try:
                context = int(row["CONTEXT"])
            except ValueError as error:
                raise ValueError("Ollama context column is not an integer") from error
            return {
                "model": row["NAME"],
                "size": row["SIZE"],
                "processor": row["PROCESSOR"],
                "context": context,
                "runner": row["RUNNER"],
            }
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="qwen3.5:4b-64k")
    parser.add_argument("--expected-context", type=int, default=65536)
    args = parser.parse_args()

    result = subprocess.run(["ollama", "ps"], check=True, capture_output=True, text=True)
    loaded = parse_ollama_ps(result.stdout, args.model)
    if loaded is None:
        print(f"FAIL: {args.model} is not loaded; run a fresh Hermes request first.", file=sys.stderr)
        return 1

    print(
        "model={model} context={context} size={size} processor={processor} runner={runner}".format(
            **loaded
        )
    )
    if loaded["context"] != args.expected_context:
        print(
            f"FAIL: expected context {args.expected_context}, got {loaded['context']}",
            file=sys.stderr,
        )
        return 1
    print("PASS: Ollama reports the expected loaded context.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
