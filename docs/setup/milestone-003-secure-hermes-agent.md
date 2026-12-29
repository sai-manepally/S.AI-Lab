# Milestone 003 — Secure Local Hermes Agent

## Project context

Sai AI Lab is a local-first AI ecosystem and AI Quality Engineering portfolio. The existing Week 2 Python evaluation harness remains in place. The target Mac mini has Apple Silicon, 16 GB unified memory, a 256 GB internal SSD, native Ollama, Docker Desktop, and an existing `qwen3.5:4b` model. The personal 2 TB HDD is outside the approved workspace and is not accessed.

## Stage 2 status

Stage 2 is approved for repository-only configuration and security-test development. Configuration and static checks are prepared. No image or model was downloaded, no container was started, and no Ollama or macOS setting was changed.

## Stage 3 status — partial

On 2026-12-24, the user ran the mount preflight, copied the example config into the ignored runtime data directory, and pulled `nousresearch/hermes-agent:v1.1.0`. The version/bootstrap command reported Hermes Agent v1.1.0 (upstream `064c0c9d`), migrated its runtime config from schema 0 to 61, generated an `API_SERVER_KEY`, and synced bundled skills. Runtime state and the generated key remain under the ignored `runtime/hermes/data/` directory. Compose did not publish a host port.

The original internal-bridge request resolved `host.docker.internal` but received TCP connection refused on port 11434. Ollama's macOS loopback API returned version `0.40.25`. With separate user approval, Docker Desktop host networking was enabled and a no-mount one-shot request from the existing Hermes image to `http://127.0.0.1:11434/v1/models` returned `qwen3.5:4b`. A fresh Hermes prompt on the original model returned the exact requested text, but `ollama ps` showed only 4,096 context. After diagnosing that the OpenAI-compatible `/v1` route did not apply the requested context, the user approved creating a model alias from existing local weights. `qwen3.5:4b-64k` was created from the repository Modelfile with all model layers reused and no download. The ignored live Hermes config selects that alias and retains both 65,536 context fields. A later one-shot Hermes query returned exactly `local model connected`; `ollama ps` confirmed the alias at 65,536 context, 4.1 GB, 100% GPU, and MLX. Hermes startup reported automatic updates to four bundled plugins (Google, Hermes mobile connector, QQ bot, and Weixin), an unexpected side effect. The current state of the Docker Desktop host-networking toggle has not been rechecked.

A one-shot `tools list` command, explicitly approved by the user, initially reported file, terminal, memory, todo, web, connections, and image generation enabled. After approval, `hermes tools disable file terminal memory todo web connections image_gen` disabled those toolsets. A later plugin update exposed `mobile_device`; it was also disabled with approval. The latest `tools list` showed `clarify` as the sole enabled toolset. This reports configured availability, not filesystem behavior. A simple Hermes prompt succeeded on the 64K alias. The original clarify test used non-interactive `chat -q`, which cannot receive a user response through the clarify callback and therefore was not a valid test. In an interactive TUI session, Hermes made one `Clarify` tool call asking, "What's your budget range for this weekend trip?" after 91.0 seconds. No other tool call appeared. This verifies that the only enabled tool can be invoked; the session ended before a user answer was supplied. Native Ollama `/api/chat` separately produced one synthetic function call at 65K on the alias.

After Hermes populated `runtime/hermes/data/skills`, default pytest discovery tried collecting bundled Microsoft Office skill tests and failed because `python-docx` and `openpyxl` are not project dependencies. Added `pytest.ini` with `testpaths = tests` to scope discovery to this project's suite. The rerun reported **24 passed in 0.06 seconds**; mount preflight approved both runtime paths. The bundled skill tests were not run.

### Prepared architecture

- Official Hermes image pinned to `nousresearch/hermes-agent:v1.1.0` and selected as `linux/arm64`.
- Ollama remains native on macOS; both template and ignored live config use `http://127.0.0.1:11434/v1` and the locally created `qwen3.5:4b-64k` alias derived from the existing weights without a download.
- Compose uses `network_mode: host` and has no `ports:` mapping. The one-shot model-list request succeeded in this mode. Host networking removes the internal bridge boundary and allows access to host-local TCP/UDP services.
- The only host mounts are `runtime/hermes/data` and `runtime/hermes/workspace`.
- Initial Hermes limits: 2 CPUs, 3 GiB RAM, 256 MiB temporary storage, and 256 processes.
- Target context: 65,536 tokens. A short Hermes request loaded the alias at 65,536 according to `ollama ps`.
- External integration toolsets are disabled in the example config; no paid provider or cloud fallback is present.

### Security checks

The test suite checks static Compose and Git configuration: allowed mounts, traversal and symlink rejection, no privileged mode, no Docker socket or credential mounts, no published ports, local Ollama provider configuration, initial context setting, and runtime-data ignore rules. These checks do not prove runtime isolation, image architecture at pull time, network egress behavior, runtime UID, or quality of tool use.

### Test record

Historical Stage 2 validation: the existing suite baseline was **13 passed in 0.04 seconds**; after static security tests, `.venv/bin/python -m pytest -q` reported **24 passed**. Context regression tests include config assertions and a unit-tested `ollama ps` parser. The latest recorded suite run reported **27 passed in 0.04 seconds**. A live Hermes-to-Ollama integration query with the alias succeeded, and `ollama ps` confirmed 65,536 context.

During the portfolio-readiness review, the 24-test suite passed again and the evaluator's mock smoke run passed all four synthetic cases. A fresh `scripts/benchmark_ollama.py` attempt was blocked by the agent sandbox with `Operation not permitted` before the HTTP request reached Ollama; this is not an Ollama model failure and supplies no new performance measurement.

## Context and resource benchmark results

Ollama metadata advertises a native 256K context for Qwen3.5 4B; this is not a runtime allocation guarantee. Fresh native API requests reached 8K, 16K, 32K, and 65,536. Earlier at 65,536, the MLX runner was 100% GPU and 4.1 GB with 32% memory free. A short request on `qwen3.5:4b-64k` took 2.851 seconds at 35.89 generated tokens/sec; `ollama ps` reported 65,536 context, 4.1 GB, 100% GPU, and MLX, with 49% memory free afterward. A separate synthetic alias tool-call request returned one `record_quality_result` call in 2.854 seconds; the function was not executed. `ollama ps` afterward reported 65,536 context, 4.4 GB, 100% GPU, and MLX, while system memory free was 52%. A one-shot Hermes query on the alias succeeded and `ollama ps` reported 65,536 context, 4.1 GB, 100% GPU, and MLX. Hermes startup unexpectedly reported auto-updating four bundled plugins. No model was downloaded or Ollama service restarted. These short prompts verify configured allocation, not a full 65K-token prompt.

## Career connection

This milestone demonstrates container configuration review, least-privilege reasoning, local-provider integration, explicit test boundaries, and resource-aware validation. In an interview, explain that static assertions are necessary but insufficient: runtime behavior still needs a controlled validation stage, and no isolated test should inspect personal host files to prove the boundary.

## Pending milestones

1. **Stage 3 — Deployment:** Image pull, bootstrap, host-network path, basic Hermes conversation on the 64K alias, and one interactive clarify call are verified. Remaining checks include a complete clarify response cycle and runtime isolation; review the automatic plugin-update behavior before additional interactive use.
2. **Stage 4 — Runtime security:** Check effective mounts, runtime user, ports, networking, and filesystem behavior using synthetic files only.
3. **Stage 5 — Functional validation:** Check local conversations, bounded tool calls, persistence, latency, and resource use.
4. **Stage 6 — Documentation closeout:** Update measured results and retain the existing evaluation harness.

## Stage 3 command sequence (partially run)

The following sequence is for the next user-approved container run. It does not pull the image or copy over the existing private config. Ensure Docker Desktop is running and host networking is enabled, then run mount preflight and a single Hermes query:

```sh
.venv/bin/python scripts/validate_hermes_mounts.py
docker compose -f infrastructure/hermes/compose.yaml run --rm hermes chat -q "Reply with exactly: local model connected"
ollama ps
```

The preflight, guarded config copy, image pull, version/bootstrap invocation, and one-shot host-network model-list check have been run. The private runtime config already exists and now selects the alias. An attempted container query failed before startup because Docker's daemon was not reachable; no image download or Ollama setting change was attempted. See [ollama-host-relay-design.md](../architecture/ollama-host-relay-design.md) for the earlier conditional bridge design.

### Context mismatch investigation

The exact Hermes v1.1.0 image supports `model.context_length` and `model.ollama_num_ctx`; its source defines `MINIMUM_CONTEXT_LENGTH = 64_000`. The error is a runtime context floor, not an overlong conversation. Hermes' custom provider sends `ollama_num_ctx` as nested `options.num_ctx` on the OpenAI-compatible `/v1` route. On Ollama 0.40.25, a fresh Hermes query loaded the original model at 4,096 according to `ollama ps`. Ollama's OpenAI compatibility documentation says `/v1` cannot set model context size, while native `/api/chat` supports `options.num_ctx`. The user approved a per-model Modelfile with `PARAMETER num_ctx 65536`; the local alias has now been created from existing weights, and the live Hermes model name was updated.

Measured staged results: baseline was 4.1 GB, 100% GPU, MLX, 4,096 context, and 37% free system memory. Fresh native API loads reached 8,192 (2.873s, 35.27 generated tokens/s; 35% free), 16,384 (2.881s, 35.10 tokens/s; 35% free), 32,768 (2.667s, 35.97 tokens/s; 34% free), and 65,536 (2.660s, 35.40 tokens/s; 32% free). At 65,536, `ollama ps` reported 4.1 GB, 100% GPU, MLX. A synthetic native `/api/chat` function call at 65,536 returned one structured call in 3.429s at 36.47 generated tokens/s; `ollama ps` confirmed 65,536 and memory free was 33%. No personal data, new model downloads, host-level Ollama settings, or service restarts were involved. These short prompts verify allocation and basic throughput, not full 65K-token prompt capacity.
