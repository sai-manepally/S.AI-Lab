from scripts.benchmark_ollama import tokens_per_second


def test_tokens_per_second_converts_nanoseconds():
    assert tokens_per_second(20, 2_000_000_000) == 10.0


def test_tokens_per_second_handles_empty_measurements():
    assert tokens_per_second(0, 1_000_000_000) == 0.0
    assert tokens_per_second(10, 0) == 0.0
