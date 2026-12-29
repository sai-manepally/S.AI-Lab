# Sai AI Lab

**A local-first AI engineering portfolio in progress.** I am applying my Senior QA Automation/SDET background to practical AI Quality Engineering work: deterministic evaluation, local model integration, agent boundaries, and security-focused validation.

This repository is an engineering learning project. It does not claim production AI experience or a finished personal AI agent.

![Current milestone: 003 active](https://img.shields.io/badge/Milestone_003-Active-orange)
![Local inference: verified](https://img.shields.io/badge/Local_inference-Verified-brightgreen)
![Clarify tool: verified](https://img.shields.io/badge/Clarify_tool-Verified-brightgreen)
![Runtime isolation: pending](https://img.shields.io/badge/Runtime_isolation-Pending-yellow)
![Automated tests: 27 passing](https://img.shields.io/badge/Tests-27_passing-brightgreen)

**Current focus:** finish secure runtime validation for Hermes, then move to Milestone 004: advanced LLM quality evaluation.

## Current status

| Area | Verified status |
| --- | --- |
| Python test suite | 27 passed in the latest recorded run. Includes mocked application tests and static configuration security tests; it does not call a live model. |
| LLM evaluation | Four synthetic cases run in mock mode. All four passed as a harness smoke check, not as model-quality evidence. |
| Native Ollama | Ollama 0.40.25 loaded the local `qwen3.5:4b-64k` alias at 65,536 context. A synthetic tool-call request returned one call in 2.854 seconds (not executed); `ollama ps` reported 4.4 GB, 100% GPU, MLX, and system memory free was 52%. |
| Hermes in Docker | Official v1.1.0 image returned the requested exact response in one-shot chat. In the interactive TUI, the sole enabled tool `clarify` made one observed call in 91.0 seconds. The call was not continued with a user answer. Startup previously reported auto-updating four bundled plugins; review of that behavior is pending. |
| Hermes to Ollama | Hermes returned `local model connected`; `ollama ps` confirmed `qwen3.5:4b-64k` at 65,536 context, 4.1 GB, 100% GPU, MLX. |
| Runtime isolation | Static Compose/mount checks pass. Effective runtime mounts, container user, and network isolation have not been independently validated. |

## Architecture

~~~mermaid
flowchart LR
  Dev[Developer]
  Tests[Pytest suite]
  Eval[LLM evaluator<br/>4 synthetic cases]
  Mock[ScriptedProvider<br/>mock only]
  CLI[Python local chat CLI]
  Ollama[Native Ollama<br/>127.0.0.1:11434]
  Model[qwen3.5:4b-64k — derived from existing local weights]
  Hermes[Hermes Agent<br/>Docker v1.1.0]
  HostNet[Docker Desktop host networking<br/>no published ports]
  Data[(runtime/hermes/data<br/>ignored by Git)]
  Work[(runtime/hermes/workspace<br/>ignored by Git)]

  Dev --> Tests
  Tests -. mocks HTTP/model behavior .-> CLI
  Dev --> Eval
  Eval --> Mock
  CLI -->|loopback API| Ollama
  Ollama --> Model
  Hermes --> HostNet
  HostNet -->|one-shot chat, 65,536 context| Ollama
  Hermes --> Data
  Hermes --> Work
~~~

The Python assistant uses Ollama through loopback on the Mac. Hermes uses Docker Desktop host networking with two dedicated runtime mounts and no published ports; this gives it broader access to host-local services. A one-shot Hermes query succeeded through the native Ollama alias, and `ollama ps` confirmed context 65,536. One interactive `clarify` tool call was observed. Runtime isolation and a full clarify question-and-answer cycle remain unverified. The four-case evaluator currently has only a deterministic scripted provider.

## Implemented slices

### Local Python chat client

- Standard-library HTTP client for Ollama's local chat endpoint.
- In-memory conversation state, help, clear, and exit controls.
- Rolls back the current user turn if the request fails.
- Unit tests mock HTTP responses; a successful real chat is not claimed here.

### LLM evaluation harness

- Loads repository-contained JSONL cases and rejects traversal, absolute paths, and symlink paths.
- Supports exact-text, phrase-presence, and JSON-array checks.
- Separates failed checks from provider errors and omits response text from reports.
- Current cases cover exact instruction following, JSON shape, uncertainty, and capability honesty.
- Mock mode uses fixed responses. It validates evaluator behavior, not model quality.

### Hermes security configuration

- Version-pinned official image tag, ARM64 platform, initial CPU/memory limits, no published ports, and Docker Desktop host networking.
- Mount preflight permits only the two dedicated runtime directories; static tests cover traversal, symlinks, extra mounts, credential/socket strings, and Git ignore rules.
- Static tests do not prove effective runtime isolation or network enforcement.
- A host-side relay design is documented as conditional. No relay is running.

## Run the verified local checks

From the repository root, with the project virtual environment available:

~~~sh
.venv/bin/python -m pytest -q
.venv/bin/python projects/llm-evaluation/evaluate.py --mock
.venv/bin/python scripts/validate_hermes_mounts.py
~~~

The evaluator output must say mode mock; its pass rate must not be reported as an LLM score. The assistant and Ollama benchmark scripts make live loopback requests and require a working local Ollama service. Assistant tests mock HTTP; benchmark tests cover token-rate math only, not a live model call.

## Security and privacy

- No paid API, cloud fallback, or subscription is part of the intended architecture.
- The personal external drive is outside the project boundary.
- Hermes runtime state, conversations, memory, credentials, and documents are ignored by Git.
- The repository root, Docker socket, home directory, and host credentials are not mounted into Hermes.
- Do not publish real conversation or runtime screenshots. Verify the live Hermes tool list and local model path before presenting it as functional.

See [AGENTS.md](AGENTS.md), the [security policy](docs/setup/security-policy.md), and the [Hermes architecture](docs/architecture/hermes-local-agent.md).

## Roadmap

### Milestone 003 — Secure local Hermes agent · in progress

- **Done:** local Qwen 3.5 4B alias at 65,536 context, Hermes-to-Ollama chat, static security checks, and one interactive `clarify` call.
- **Next:** inspect effective container mounts and user, validate runtime boundaries with synthetic files, review the bundled plugin auto-update behavior, and complete a clarify reply cycle.

### Milestone 004 — Advanced LLM quality evaluation · next

Implement measurable checks for accuracy, grounding, instruction following, consistency, latency, structured output, and regression. Keep mocked tests separate from local-model integration results.

Later milestones cover RAG quality, bounded Playwright agents, AI security and guardrails, and reliability monitoring.

The detailed plan and portfolio drafts are in [docs/learning-notes/career-roadmap.md](docs/learning-notes/career-roadmap.md) and [docs/portfolio/linkedin-showcase-draft.md](docs/portfolio/linkedin-showcase-draft.md).
