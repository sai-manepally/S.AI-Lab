# Hermes Local Agent Architecture

## Scope

Milestone 003 prepares a local Hermes agent configuration without changing Ollama or starting Docker. Hermes runs in Docker; Ollama remains native on macOS for Apple Silicon inference.

## Components and data flow

```text
Hermes CLI container (linux/arm64, pinned v1.1.0)
  ├── /opt/data  ← repository/runtime/hermes/data (private state, writable)
  ├── /workspace ← repository/runtime/hermes/workspace (approved file workspace)
  └── Docker Desktop host networking → 127.0.0.1:11434/v1
                                      ↓
                             native Ollama on macOS
                                      ↓
                            qwen3.5:4b-64k
```

Compose uses `network_mode: host`, with no `ports:` mapping. Docker Desktop's **Enable host networking** setting must be on, and Hermes targets Ollama through `127.0.0.1:11434`. A one-shot no-mount container using this mode successfully retrieved the local `qwen3.5:4b` model list. This mode removes the previous `internal: true` bridge boundary: Hermes can reach other host-local TCP/UDP services, and host software can reach services exposed by the container. It does not change Ollama's bind address. Keep Hermes toolsets disabled and validate which services Hermes starts before using this configuration for an interactive session. The setting was enabled for the one-shot test; its present state has not been rechecked.

## Local model and context

Hermes v1.1.0 enforces a 64,000-token minimum for reliable tool use and supports `model.context_length` plus `model.ollama_num_ctx`. Hermes' OpenAI-compatible `/v1` request left the original model at 4,096 in `ollama ps`. Ollama's OpenAI compatibility documentation says context size cannot be set through `/v1`; use a Modelfile parameter instead. We created `qwen3.5:4b-64k` locally from the existing model using `infrastructure/ollama/Modelfile.qwen3.5-64k`; Ollama reused existing layers and did not download a model. The live Hermes config now selects this alias. A fresh Hermes query returned the exact response `local model connected`; `ollama ps` confirmed the alias at context 65,536 (4.1 GB, 100% GPU, MLX). Startup reported automatic updates to four bundled plugins (Google, Hermes mobile connector, QQ bot, and Weixin), an unexpected side effect. This verifies a basic conversation, but not tool execution or runtime isolation. See [Ollama's OpenAI compatibility docs](https://github.com/ollama/ollama/blob/main/docs/api/openai-compatibility.mdx) and the [Qwen3.5 4B model page](https://ollama.com/library/qwen3.5:4b).

The native Ollama staged context test reached 8K, 16K, 32K, and 65,536. A synthetic function-call request through native `/api/chat` on the alias returned one `record_quality_result` call in 2.854 seconds; the function was not executed. `ollama ps` afterward showed 4.4 GB, 100% GPU, MLX, and 65,536 context; system memory free was 52%. A fresh Hermes query returned the exact response, and `ollama ps` confirmed the alias at 65,536 context (4.1 GB, 100% GPU, MLX). The earlier `chat -q` attempt did not exercise `clarify` because it had no interactive user-response flow. In the interactive TUI, Hermes made one `Clarify` tool call asking, "What's your budget range for this weekend trip?" after 91.0 seconds. No other tool call appeared. This verifies clarify invocation, but not a completed follow-up exchange. The short model prompts do not verify a full-window fill.

## Container restrictions

- Official image version tag: `nousresearch/hermes-agent:v1.1.0`; Compose selects `linux/arm64`.
- 2 CPU and 3 GiB memory limits, 256 MiB `/tmp`, and 256 process cap are initial conservative settings.
- `no-new-privileges:true` is enabled. The image's own entrypoint is retained because its service manager performs the runtime privilege drop.
- Only the two dedicated runtime directories are mounted. There is no Docker socket, home directory, repository root, SSH material, or host credential mount.
- Browser, web search/extraction, connection management, computer-use, scheduled-task, delegation, messaging, code-execution, TTS, vision, skills, session-search, file, terminal, memory, todo, and image-generation toolsets are disabled in the example config. This is a repository template only. The already-created private runtime config was not changed, and its effective tool list showed several of these toolsets enabled.
- No cloud provider, API key, external messaging integration, or published service port is configured.

## Known limitations

Static tests cannot establish the image's registry manifest, runtime UID, Docker Desktop internal-network routing, memory behavior, or actual tool-call quality. These are Stage 3 checks and require separate approval for image pull and container execution.
