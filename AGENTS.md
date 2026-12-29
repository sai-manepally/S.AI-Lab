# Sai AI Lab Agent Instructions

## Approved filesystem boundary

- The repository root is the only approved filesystem workspace.
- Keep all reads, writes, generated files, test fixtures, and command working directories inside this repository.
- Never inspect parent or sibling directories, Desktop, Documents, Downloads, Photos, external drives, or personal files.
- Never mount the repository root into a container. Mount only the dedicated runtime directories documented for that service.
- Before using a permission escalation, request explicit approval for that individual operation. Do not use `sudo` or administrator privileges.
- Do not follow or accept mount paths whose symlinks resolve outside the repository. Prefer rejecting symlinks in mount path components.

## Secrets and infrastructure

- Keep credentials, conversation history, memory, runtime state, and personal documents out of Git.
- Do not mount the Docker socket, host home directory, SSH keys, Git credentials, or other host credentials.
- Do not expose local services to the public internet.
- Do not download Docker images or AI models, start containers, change host configuration, or change Ollama configuration without the user's explicit approval for that stage.
- Do not install dependencies without explaining the exact command and receiving approval.
- Never push changes automatically. Do not commit unless the user explicitly asks.

## Engineering practice

- Read existing project documentation and tests before changing a project.
- Preserve user changes and Git staging state. Never unstage, delete, or overwrite existing user changes without approval.
- Do not claim tests, benchmarks, or runtime behavior succeeded unless they were actually run and observed.
- Separate static configuration checks from runtime isolation checks in reports.
- Use synthetic test data only. Do not use personal documents as fixtures.
- Document architectural decisions, limitations, validation results, and the next milestone.
