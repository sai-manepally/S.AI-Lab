# Sai AI Lab Security Policy

## Filesystem boundary

The cloned Sai AI Lab repository is the only approved filesystem workspace. Agents, scripts, and containers must not inspect or modify parent/sibling folders, personal directories, or external drives. Any proposed access outside the repository needs explicit owner approval before it happens.

The Hermes container may bind mount only:

- `runtime/hermes/data` at `/opt/data` for its private state.
- `runtime/hermes/workspace` at `/workspace` for approved work files.

The repository root, personal HDD, home directory, Docker socket, SSH keys, Git credentials, and other host credentials are prohibited mounts. A symlink in either mount path is rejected by the preflight validator so a source cannot redirect outside the repository.

## Runtime and network

- Do not use sudo, privileged containers, or administrator access.
- Keep services unpublished and do not expose them to the public internet.
- Use native local Ollama through `127.0.0.1` only with Docker Desktop host networking; do not configure paid providers or cloud fallback.
- Host networking removes the Compose internal-bridge boundary and grants the container access to host-local TCP/UDP services. Keep toolsets disabled and do not start Hermes interactively until the owner accepts this trade-off. Do not change the Docker Desktop setting or start containers without explicit stage approval.
- Keep external integrations, messaging, browser automation, scheduling, delegation, and unrelated tools disabled initially.
- Ask before downloading images/models, installing dependencies, changing system settings, changing Ollama configuration, or starting infrastructure.

## Git and privacy

Hermes runtime data, chat sessions, memory, credentials, and user documents under `runtime/hermes/` are ignored. Only empty-directory placeholders are tracked. Never add real personal documents or secrets to fixtures. Review staged changes and do not alter Git staging without approval.

## Validation terms

Static configuration tests inspect repository files, configured mounts, denylisted mount paths, resource/security options, and ignore rules. They do not prove that a running container is isolated or that network policy is enforced. Runtime isolation requires approved Docker validation; personal files must not be accessed as part of that validation.
