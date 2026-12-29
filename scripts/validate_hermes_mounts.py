"""Validate Hermes bind mount sources without following symlinks."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable, List, Tuple


REPOSITORY_ROOT = Path(__file__).absolute().parent.parent
COMPOSE_FILE = REPOSITORY_ROOT / "infrastructure" / "hermes" / "compose.yaml"
EXPECTED_MOUNTS = {
    ("../../runtime/hermes/data", "/opt/data"),
    ("../../runtime/hermes/workspace", "/workspace"),
}


def parse_mounts(compose_text: str) -> List[Tuple[str, str]]:
    """Read the simple bind-mount list used by our Compose service."""
    in_volumes = False
    mounts: List[Tuple[str, str]] = []
    for line in compose_text.splitlines():
        if line == "    volumes:":
            in_volumes = True
            continue
        if in_volumes and line.startswith("    ") and not line.startswith("      - "):
            break
        if in_volumes and line.startswith("      - "):
            spec = line[len("      - ") :]
            source, separator, destination = spec.partition(":")
            if not separator or not source or not destination or ":" in destination:
                raise ValueError("Unsupported Hermes volume entry")
            mounts.append((source, destination))
    return mounts


def validate_mount_source(
    source: str,
    repository_root: Path = REPOSITORY_ROOT,
    compose_directory: Path = COMPOSE_FILE.parent,
) -> Path:
    """Return a lexically contained source path, rejecting escapes and symlinks.

    The function deliberately checks each component with `is_symlink()` and
    never resolves a candidate path, so an escaping symlink target is not read.
    """
    root = Path(os.path.normpath(str(repository_root.absolute())))
    compose_dir = Path(os.path.normpath(str(compose_directory.absolute())))
    relative_source = Path(source)
    if relative_source.is_absolute():
        raise ValueError("Absolute host mount paths are forbidden")

    candidate = Path(os.path.normpath(str(compose_dir / relative_source)))
    try:
        relative = candidate.relative_to(root)
    except ValueError as exc:
        raise ValueError("Host mount path escapes the repository") from exc

    current = root
    for component in relative.parts:
        if component in ("", ".", ".."):
            raise ValueError("Non-normalized mount path component")
        current = current / component
        if current.is_symlink():
            raise ValueError("Symlinks are forbidden in Hermes mount paths")
    if not current.is_dir():
        raise ValueError("Hermes mount source must be an existing directory")
    return current


def validate_compose_mounts(compose_text: str) -> Iterable[Path]:
    mounts = parse_mounts(compose_text)
    if set(mounts) != EXPECTED_MOUNTS or len(mounts) != len(EXPECTED_MOUNTS):
        raise ValueError("Hermes must mount only its two dedicated runtime directories")
    return [validate_mount_source(source) for source, _ in mounts]


def main() -> int:
    compose_text = COMPOSE_FILE.read_text(encoding="utf-8")
    for path in validate_compose_mounts(compose_text):
        print("approved Hermes mount source:", path.relative_to(REPOSITORY_ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
