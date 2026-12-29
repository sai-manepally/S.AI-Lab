import pytest

from scripts.validate_ollama_context import parse_ollama_ps


def test_parse_ollama_ps_context_size_and_gpu_runner():
    output = """NAME          ID              SIZE      PROCESSOR    CONTEXT    RUNNER    UNTIL
qwen3.5:4b    7f3251fa6878    4.1 GB    100% GPU     65536      mlx       4 minutes from now
"""

    assert parse_ollama_ps(output, "qwen3.5:4b") == {
        "model": "qwen3.5:4b",
        "size": "4.1 GB",
        "processor": "100% GPU",
        "context": 65536,
        "runner": "mlx",
    }


def test_parse_ollama_ps_returns_none_when_model_is_not_loaded():
    output = "NAME    ID    SIZE    PROCESSOR    CONTEXT    RUNNER    UNTIL\n"

    assert parse_ollama_ps(output, "qwen3.5:4b") is None


def test_parse_ollama_ps_rejects_unknown_table_format():
    with pytest.raises(ValueError, match="unrecognized"):
        parse_ollama_ps("MODEL SIZE CONTEXT\nqwen3.5:4b 4GB 65536\n", "qwen3.5:4b")
