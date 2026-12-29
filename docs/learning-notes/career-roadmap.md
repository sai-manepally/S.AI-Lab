# AI Quality Engineering Career Roadmap

The portfolio develops from established QA/SDET strengths into AI quality, reliability, and security engineering. Each milestone should produce working code, automated checks, documentation, measurable evidence, and an interview explanation.

| Milestone | Engineering focus | Career evidence |
| --- | --- | --- |
| 001 — Local AI foundation | Ollama, local model checks, Python environment, safe workspace | Explain local inference trade-offs and environment verification. |
| 002 — LLM evaluation harness | Deterministic evaluation cases and baseline tests | Show how to test answer behavior beyond HTTP status codes. |
| 003 — Secure local Hermes agent | Container boundaries, local provider setup, resource limits, isolation checks | Explain threat boundaries, configuration testing, and what static tests cannot prove. |
| 004 — Advanced LLM quality evaluation | Accuracy, grounding, instruction following, consistency, latency, structured output, regression | Define metrics and control nondeterminism with repeatable test sets. |
| 005 — RAG quality testing | Retrieval relevance, citation support, context handling, injection resistance | Separate retrieval failures from generation failures. |
| 006 — AI-assisted Playwright testing | Bounded agent actions, deterministic browser fixtures, approval gates | Apply familiar UI automation practices to agent-driven tests. |
| 007 — AI security and guardrails | Prompt injection, data boundaries, tool authorization, refusal behavior | Demonstrate threat modeling and negative testing. |
| 008 — AI reliability and monitoring | Latency, error budgets, quality drift, resource usage, reporting | Connect AI quality signals to production reliability decisions. |

For each implemented feature, document: the failure mode it addresses, the metric or oracle used, deterministic test coverage, production limitations, and a concise interview explanation. Keep measured results distinct from mocked examples.
