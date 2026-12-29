# LinkedIn and Portfolio Showcase Draft

**Status: draft only. Do not publish until the local inference and Hermes gaps below are resolved or clearly disclosed.**

## Readiness decision

Sai AI Lab is **ready to present as an in-progress AI Quality Engineering learning portfolio**, but it is **not ready to present as a working local AI agent or validated AI quality platform**.

Evidence for a credible in-progress project:

- 24 Python tests passed in the latest review (0.05 seconds).
- Four synthetic evaluator cases passed in mock mode; the result is explicitly a harness smoke test.
- The evaluator separates deterministic response checks from provider errors and keeps response text out of its report.
- Static Hermes Compose tests cover allowed mounts, traversal and symlink rejection, no Docker socket/credentials, no published ports, local provider settings, and ignored runtime state.
- The official Hermes v1.1.0 image pull and version/bootstrap were observed; a TUI screenshot showed qwen3.5:4b selected.

Limits that must accompany any public description:

- No verified real-model evaluation score exists. The mock result is not an LLM score.
- The Python assistant's unit tests mock HTTP. The fresh live benchmark attempt in this agent environment failed with Operation not permitted before sending a request.
- The existing local weights now have a `qwen3.5:4b-64k` alias, and native Ollama reports its 65,536 context. A one-shot Hermes chat on the alias succeeded, and the interactive TUI made one `clarify` call. Runtime isolation and a full clarify response cycle remain unverified.
- No successful Hermes conversation or agent tool call has been observed.
- Filesystem/network security evidence is static only; runtime isolation is not independently proved.
- Current recorded performance figures are historical short-prompt warm measurements from Milestone 001, not a current benchmark or memory profile.

## Technical summary

Sai AI Lab is a local-first Python portfolio exploring how established QA practices apply to AI systems. Its current code includes a small in-memory Ollama chat client, a deterministic JSONL evaluation harness, and static security tests for a Docker-based Hermes configuration. The evaluation suite deliberately distinguishes mocked harness checks from live-model evidence. The next engineering task is to resolve Hermes v1.1.0's 4K Ollama `/v1` context using a model-scoped local Modelfile, then validate agent tool execution.

## Architecture diagram

~~~mermaid
flowchart TB
  subgraph Host[Apple Silicon Mac mini]
    Py[Python assistant]
    Eval[Evaluation harness]
    Ollama[Ollama on loopback]
    Model[qwen3.5:4b]
    Ollama --> Model
    Py -->|HTTP chat| Ollama
    Eval -->|currently scripted mock| Mock[Fixed synthetic responses]
  end
  subgraph Docker[Docker Desktop]
    H[Hermes Agent v1.1.0]
    D[(Private Hermes data)]
    W[(Approved Hermes workspace)]
    H --- D
    H --- W
  end
  H -. host-gateway resolves;<br/>TCP 11434 currently refused .-> Ollama
~~~

## Current roadmap

| Stage | Status | Evidence/next gate |
| --- | --- | --- |
| Local AI foundation | Implemented and live-tested | Fresh native Ollama requests reached 8K, 16K, 32K, and 65,536. At 65K: 4.1 GB, 100% GPU/MLX, 32% memory free, 35.40 generated tokens/sec on a short prompt. Full-context fill remains untested. |
| LLM evaluation harness | Implemented, mock-validated | Four synthetic cases and evaluator unit tests; a real local provider and baseline remain pending. |
| Secure Hermes agent | Partial | Image/version, basic chat on the 64K alias, tool restrictions, and one interactive clarify call were verified. Runtime isolation remains unverified. |
| Advanced LLM quality evaluation | Planned | Add reference-grounded accuracy, instruction checks, consistency, JSON schema checks, latency, and regression baselines. |
| RAG quality testing | Planned | Retrieval relevance, evidence support, citation and injection tests. |
| AI-powered Playwright testing | Planned | Bounded browser actions, deterministic test fixtures, explicit approvals. |
| AI security/reliability | Planned | Tool authorization, prompt injection, failure handling, quality drift, and monitoring. |

## Automated test results

| Check | Result | Interpretation |
| --- | --- | --- |
| Project pytest suite | 24 passed in 0.05 seconds | Includes mocked assistant/evaluator tests and static Compose/security tests; no live-model requests. |
| Evaluator mock mode | 4/4 cases passed | Fixed scripted responses verify the harness only. Not an LLM score. |
| Hermes mount preflight | Both dedicated runtime directories approved | Static lexical/symlink check; not a Docker runtime proof. |
| Live Ollama benchmark attempt | Blocked by agent sandbox Operation not permitted before request | No fresh latency/token results from this review. |
| Hermes model-list request | Host name resolved; TCP connection refused | Container cannot currently reach loopback-only Ollama. |

Historical Milestone 001 warm short-prompt figures: 4K context 36.44 generated tokens/sec and 0.936 seconds elapsed; 8K context 35.03 tokens/sec and 0.907 seconds elapsed. Both used a 26-token prompt and generated 30 tokens. They do not measure memory, full-context behavior, quality, or current performance.

## Skills demonstrated by implementation

**Demonstrated in this repository:** Python, Pytest, mocked HTTP testing, deterministic assertions, JSONL test-data validation, path-boundary checks, provider-error reporting, Docker Compose policy review, and separation of static from runtime security claims.

**Currently being developed, not yet demonstrated as completed capability:** real-model LLM evaluation, RAG quality measurement, reliable Hermes tool calling, prompt-injection resistance, AI monitoring, and production AI reliability.

Positioning: an experienced Senior QA Automation Engineer applying SDET methods to local AI systems and building practical AI Quality Engineering evidence. Do not claim production AI expertise based on this repository.

## Screenshot recommendations

1. **Pytest output:** show the 24 passed summary with the repository name, but hide shell usernames, local absolute paths, notifications, and unrelated windows.
2. **Mock evaluation report:** show the mode as mock and the four case categories. Add a visible caption that these are harness checks, not model-quality results.
3. **Architecture diagram:** capture the Mermaid diagram with its blocked arrow. Replace that label only after a validated connection.
4. **Security test code:** show mount allowlisting and traversal/symlink tests, labelled static checks.
5. **Hermes screen:** do not use the current TUI screenshot as proof of a working assistant. It showed web and connection-management tools available, and no response from Ollama. Use a new sanitized screenshot only after connection and tool restrictions are verified; never show session IDs, conversations, memory, or secrets.
6. **Benchmark chart:** wait until a current run records context, prompt/output tokens, elapsed time, throughput, and measured memory. Preserve the benchmark date and conditions.

## 30–60 second demonstration plan

This demo showcases the verified engineering slice; it does not pretend the agent is working.

| Time | Show | Explain |
| --- | --- | --- |
| 0–10 sec | README status and Mermaid architecture | Local-first design; identify the current Hermes-to-Ollama blocker. |
| 10–25 sec | Run pytest and show the summary | The suite combines mocked behavior tests and static security tests; no live model calls. |
| 25–40 sec | Run evaluator in mock mode | Show instruction, JSON shape, uncertainty, and capability-honesty cases; explicitly call it a harness smoke test. |
| 40–55 sec | Show evaluator checks and path guard | Explain test oracles, provider error separation, and repository boundary checks. |
| 55–60 sec | Show roadmap | State the next gate is a safe local inference integration and live baseline. |

## LinkedIn Featured description

**Sai AI Lab — Local AI and AI Quality Engineering portfolio (in progress)**

An open engineering workspace applying QA/SDET methods to local AI systems. Current work includes a Python evaluation harness, deterministic synthetic test cases, mocked assistant tests, and static Docker filesystem/network policy checks. The Hermes-to-Ollama integration is still being validated; no production AI claim is made.

## LinkedIn Projects section description

**Sai AI Lab | Local AI and AI Quality Engineering**

Building a local-first portfolio with Python, Pytest, Ollama, Docker Compose, and Hermes Agent. Implemented a repository-contained JSONL evaluation harness with exact-text, phrase, and JSON-array checks; provider-error reporting; an in-memory local chat client; and static mount/security tests. Current evaluation results are mock-only, and Hermes container access to loopback Ollama remains unresolved. Next: safe local integration, real-model quality baselines, RAG evaluation, agent security, and reliability metrics.

## LinkedIn announcement draft

I’m building **Sai AI Lab**, a local-first engineering portfolio as I move from Senior QA Automation/SDET work toward AI Quality Engineering.

My first slices focus on engineering discipline rather than model demos: a Python JSONL evaluation harness with explicit deterministic checks, a local Ollama chat client with mocked failure-path tests, and static security tests for a Docker-based agent configuration. The test suite currently passes 24 tests. The evaluator’s four-case result is mock-only, so I’m not presenting it as a model score.

I’ve also brought up the official Hermes container image, but the container still cannot reach Ollama’s loopback-only API. I’m documenting that boundary and evaluating a narrowly scoped design before changing any host settings. The agent integration, tool calls, and runtime isolation are not yet validated.

That distinction is part of the work: separate a passing test harness from model quality, configuration checks from runtime security, and a selected model from a functioning agent.

Next I’m working toward a controlled local inference baseline, then grounding, consistency, structured-output, prompt-injection, and regression tests.

I’ll share the repository once its README and evidence are ready for public review.

## Publication gate

Before adding a public repository link or calling the Hermes agent functional, require: a successful local inference test from the container, a successful basic Hermes conversation, verified disabled web/connection tools, a reviewed host relay or other approved connectivity design, and runtime mount/network validation. Keep the mock test result and historical benchmark clearly labelled if published earlier.
