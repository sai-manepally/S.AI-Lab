"""Static security checks for the prepared Hermes Compose configuration."""

from pathlib import Path
import os
import tempfile

import pytest

from scripts.validate_hermes_mounts import (
    COMPOSE_FILE,
    REPOSITORY_ROOT,
    parse_mounts,
    validate_compose_mounts,
    validate_mount_source,
)


COMPOSE_TEXT = COMPOSE_FILE.read_text(encoding="utf-8")
CONFIG_FILE = REPOSITORY_ROOT / "infrastructure" / "hermes" / "config.example.yaml"
CONFIG_TEXT = CONFIG_FILE.read_text(encoding="utf-8")
MODELFILE = REPOSITORY_ROOT / "infrastructure" / "ollama" / "Modelfile.qwen3.5-64k"
MODELFILE_TEXT = MODELFILE.read_text(encoding="utf-8")


def test_only_authorized_runtime_directories_are_mounted():
    assert set(parse_mounts(COMPOSE_TEXT)) == {
        ("../../runtime/hermes/data", "/opt/data"),
        ("../../runtime/hermes/workspace", "/workspace"),
    }
    approved_paths = validate_compose_mounts(COMPOSE_TEXT)
    assert {path.relative_to(REPOSITORY_ROOT).as_posix() for path in approved_paths} == {
        "runtime/hermes/data",
        "runtime/hermes/workspace",
    }


def test_extra_host_mount_is_rejected():
    modified = COMPOSE_TEXT.replace(
        "      - ../../runtime/hermes/workspace:/workspace\n",
        "      - ../../runtime/hermes/workspace:/workspace\n"
        "      - ../../../../personal-files:/personal-files\n",
    )
    with pytest.raises(ValueError, match="only its two dedicated runtime directories"):
        validate_compose_mounts(modified)


@pytest.mark.parametrize("source", ["../../../outside", "../../../../tmp", "/Users/example/Documents"])
def test_path_traversal_and_absolute_mounts_are_rejected(source):
    with pytest.raises(ValueError):
        validate_mount_source(source)


def test_symlink_mount_component_is_rejected_without_following_target():
    with tempfile.TemporaryDirectory(dir=REPOSITORY_ROOT / "tests" / "security") as temp_dir:
        temp_root = Path(temp_dir)
        mount_link = temp_root / "escape"
        os.symlink("/private/tmp/this-target-is-not-opened", mount_link)
        with pytest.raises(ValueError, match="Symlinks"):
            validate_mount_source("escape", temp_root, temp_root)


def test_container_is_not_privileged_and_has_no_docker_socket_or_credentials():
    assert not any(line.strip().startswith("privileged:") for line in COMPOSE_TEXT.splitlines())
    forbidden = (
        "/var/run/docker.sock",
        "/.ssh",
        ".aws",
        ".config/gh",
        "~/.",
        "env_file:",
    )
    assert not any(value in COMPOSE_TEXT for value in forbidden)
    assert "no-new-privileges:true" in COMPOSE_TEXT


def test_no_published_ports_and_host_network_mode_is_explicit():
    assert not any(line.startswith("    ports:") for line in COMPOSE_TEXT.splitlines())
    assert "network_mode: host" in COMPOSE_TEXT
    assert "host.docker.internal:host-gateway" not in COMPOSE_TEXT
    assert not any(line.strip() == "networks:" for line in COMPOSE_TEXT.splitlines())


def test_official_hermes_release_is_version_pinned_for_apple_silicon():
    assert "image: nousresearch/hermes-agent:v1.1.0" in COMPOSE_TEXT
    assert "platform: linux/arm64" in COMPOSE_TEXT


def test_provider_is_local_ollama_only_and_context_is_staged():
    assert "provider: custom" in CONFIG_TEXT
    assert "model: qwen3.5:4b-64k" in CONFIG_TEXT
    assert "http://127.0.0.1:11434/v1" in CONFIG_TEXT
    assert 'api_key: "none"' in CONFIG_TEXT
    assert "context_length: 65536" in CONFIG_TEXT
    assert "ollama_num_ctx: 65536" in CONFIG_TEXT
    assert "FROM qwen3.5:4b" in MODELFILE_TEXT
    assert "PARAMETER num_ctx 65536" in MODELFILE_TEXT
    forbidden = ("openrouter", "anthropic", "api.openai.com", "openai.com", "ollama.com")
    assert not any(value in CONFIG_TEXT.lower() for value in forbidden)
    for toolset in (
        "browser",
        "web",
        "connections",
        "messaging",
        "cronjob",
        "file",
        "terminal",
        "memory",
        "todo",
        "image_gen",
    ):
        assert f"    - {toolset}" in CONFIG_TEXT


def test_runtime_personal_state_is_ignored_but_directory_placeholders_are_trackable():
    ignore_text = (REPOSITORY_ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "runtime/hermes/data/**" in ignore_text
    assert "runtime/hermes/workspace/**" in ignore_text
    assert "!runtime/hermes/data/.gitkeep" in ignore_text
    assert "!runtime/hermes/workspace/.gitkeep" in ignore_text
    assert (REPOSITORY_ROOT / "runtime/hermes/data/.gitkeep").is_file()
    assert (REPOSITORY_ROOT / "runtime/hermes/workspace/.gitkeep").is_file()
