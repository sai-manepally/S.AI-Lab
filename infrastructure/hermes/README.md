# Hermes Agent — local Docker configuration

This directory contains the reviewed Compose and example Hermes configuration for Milestone 003. Stage 2 prepares configuration and static security checks only. It does not download the image, change Ollama, or start a container.

## Architecture

- Hermes uses the official `nousresearch/hermes-agent:v1.1.0` image, pinned to a version tag and constrained to `linux/arm64`.
- Ollama stays native on macOS. Hermes targets its OpenAI-compatible API at `http://127.0.0.1:11434/v1` and will select a derived `qwen3.5:4b-64k` local tag based on the existing `qwen3.5:4b` weights.
- Compose uses `network_mode: host` and has no `ports:` mapping. Docker Desktop's **Enable host networking** setting is required. A one-shot no-mount check returned the local `qwen3.5:4b` model list through this route.
- Host networking removes the `internal: true` bridge boundary and grants Hermes broader access to host-local TCP/UDP services. The no-ports rule does not restore that isolation. Keep toolsets disabled and validate Hermes service listeners before an interactive run. The Desktop setting was enabled for the one-shot check; its present state has not been rechecked.
- Only `runtime/hermes/data` and `runtime/hermes/workspace` are bind mounted. The repository root, Docker socket, home directory, credentials, and external drives are not mounted.
- The data mount contains Hermes configuration, memory, sessions, and other private runtime state. The example config disables file, terminal, memory, todo, and image-generation tools until their effective runtime scope is validated. If these tools are later enabled, the workspace mount is the only project-approved location for file actions.
- The official image's entrypoint manages its runtime privilege drop. The Compose file adds `no-new-privileges`, a PID cap, and CPU/memory limits. It does not override the image user or drop all capabilities, which could interfere with that entrypoint. Stage 3 must verify startup behavior before adding further restrictions.

## Configuration and current validation

The private runtime config points to the local endpoint and selects `qwen3.5:4b-64k`, with both Hermes context fields set to 65,536. This local tag was created from the already-installed `qwen3.5:4b` using `infrastructure/ollama/Modelfile.qwen3.5-64k`; Ollama reused the existing model layers and downloaded nothing. `ollama show --parameters` reported `num_ctx 65536`. A short native Ollama request completed in 2.851 seconds at 35.89 generated tokens/sec, and `ollama ps` reported the alias loaded at context 65,536, 4.1 GB, 100% GPU, MLX. System memory free was 49% after the run. These short prompts verify configured allocation, not the ability to fill the full 65K context.

The one-shot Hermes query using the alias returned the exact requested text, `local model connected`. A following `ollama ps` showed `qwen3.5:4b-64k`, 65,536 context, 4.1 GB, 100% GPU, and MLX. Hermes startup also reported automatically updating four bundled plugins (Google, Hermes mobile connector, QQ bot, and Weixin); this was unexpected, and no plugin setting was changed. After disabling `mobile_device`, `tools list` showed `clarify` as the only enabled toolset. The earlier `chat -q` check was the wrong validation path for `clarify`: it is non-interactive and has no user-response flow. In the interactive TUI, the same toolset made one real call, `Clarify("What's your budget range for this weekend trip?")`, in 91.0 seconds. No other tool call appeared. This verifies basic clarify invocation; the tool was not continued with a user answer. A separate synthetic native Ollama tool-call request on the alias returned exactly one `record_quality_result` call in 2.854 seconds; the function was not executed. Runtime isolation is also unverified.

## Resource starting point

Compose limits the Hermes container to 2 CPUs and 3 GiB RAM, with 256 MiB temporary storage. This is a starting allocation, not a measured requirement. Ollama and its model run outside the container and share the Mac's 16 GB unified memory, so the total memory pressure must be measured during Stage 3.

## Validation boundary

`tests/security/test_hermes_compose_security.py` and `scripts/validate_hermes_mounts.py` are static checks of repository configuration and mount-path handling. They do not prove runtime network isolation, actual container UID, image architecture at registry resolution, or Ollama connectivity. Those require approved Stage 3 runtime checks.
