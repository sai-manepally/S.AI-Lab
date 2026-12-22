"""Measure a local Ollama model at selected context sizes."""

from __future__ import annotations

import argparse
import json
import time
from urllib.request import Request, urlopen


def tokens_per_second(token_count: int, duration_ns: int) -> float:
    """Convert Ollama's token count and nanosecond duration to tokens/sec."""
    if token_count <= 0 or duration_ns <= 0:
        return 0.0
    return token_count * 1_000_000_000 / duration_ns


def generate(model: str, context_size: int, host: str) -> dict:
    payload = {
        "model": model,
        "prompt": "In one short sentence, explain why an AI system needs evaluation tests.",
        "stream": False,
        "think": False,
        "options": {"num_ctx": context_size, "num_predict": 64, "temperature": 0},
    }
    request = Request(
        host.rstrip("/") + "/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started = time.perf_counter()
    with urlopen(request, timeout=300) as response:
        result = json.load(response)
    elapsed = time.perf_counter() - started
    return {
        "model": model,
        "context_size": context_size,
        "response": result.get("response", "").strip(),
        "elapsed_seconds": round(elapsed, 3),
        "model_load_seconds": round(result.get("load_duration", 0) / 1_000_000_000, 3),
        "prompt_tokens": result.get("prompt_eval_count", 0),
        "prompt_tokens_per_second": round(
            tokens_per_second(result.get("prompt_eval_count", 0), result.get("prompt_eval_duration", 0)), 2
        ),
        "generated_tokens": result.get("eval_count", 0),
        "generation_tokens_per_second": round(
            tokens_per_second(result.get("eval_count", 0), result.get("eval_duration", 0)), 2
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="qwen3.5:4b")
    parser.add_argument("--host", default="http://127.0.0.1:11434")
    parser.add_argument("--contexts", type=int, nargs="+", default=[4096, 8192])
    args = parser.parse_args()
    for context_size in args.contexts:
        print(json.dumps(generate(args.model, context_size, args.host), ensure_ascii=False))


if __name__ == "__main__":
    main()
