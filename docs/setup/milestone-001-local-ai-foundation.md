# Milestone 001: Local AI Foundation

## Discovery report

Discovery was performed with read-only checks on the internal workspace and system tools. The external 2 TB HDD was not accessed.

| Area | Finding |
| --- | --- |
| Operating system | macOS 27.3.1, build 26C91 |
| Hardware | Apple M6 Mac mini, Apple Silicon (`arm64`), 16 GB unified memory |
| Internal storage | 148 GiB available on `/System/Volumes/Data` at discovery |
| Python | Python 3.9.6; pip 21.2.4 |
| Git | 2.54.0 (Apple Git-157) |
| Docker | CLI 29.10.2 present; daemon availability not yet checked |
| Ollama | Installed from the official installer; bundled CLI is 0.40.25; local API is listening on `127.0.0.1:11434`; standard `ollama` command is not on PATH because installer could not complete its `sudo` symlink step |
| Ollama model | `qwen3.5:4b` downloaded successfully (4.0 GB); no models existed before setup |
| Test tooling | `pytest` 8.4.2 installed in `.venv`; `uv` is not installed |
| IDE | IntelliJ IDEA 2026.3.2 (build 263.9005.84); Python Community Edition 263.9005.84 loaded after restart; project SDK resolves to `.venv/bin/python` (Python 3.9.6) |
| Workspace | Existing project was otherwise empty and had no commits |

## Architecture proposal

- Run model inference locally with Ollama on loopback.
- Use a project-scoped Python virtual environment for Python tools and dependencies.
- Keep project documentation, code, and local test data on the internal workspace.
- Add later services only when a project milestone needs them; bind local services to loopback and do not expose them publicly.
- Benchmark small quantized models and 4K/8K contexts before choosing runtime defaults on 16 GB unified memory.

## Security and isolation

- No access to the personal external HDD.
- Keep `.env` and other local secret files out of Git.
- Do not put credentials, personal documents, or private data into model prompts or test fixtures.
- Keep Ollama and future local interfaces on loopback; do not configure public port forwarding.
- Use Docker only for a concrete isolation need and keep host mounts limited to this project.

## Setup status

The agreed folders, Python environment, test runner, Ollama model, and compatible IntelliJ Python plugin are installed. IntelliJ loaded the plugin and resolved the project SDK to `$PROJECT_DIR$/.venv/bin/python`. Run the bundled Ollama CLI by its full path until the PATH link is configured through the normal installer flow.

### Verification record

| Check | Result |
| --- | --- |
| Project environment | `.venv` uses Python 3.9.6 |
| Test runner | `pytest` 8.4.2 |
| Automated tests | 2 passed |
| Ollama API | `GET http://127.0.0.1:11434/api/version` returned 0.40.25 |
| Model inventory | `qwen3.5:4b` present, 4.0 GB |
| Benchmark prompt | "In one short sentence, explain why an AI system needs evaluation tests." |
| 4K context | 26 prompt tokens; 30 generated tokens; 36.44 generated tokens/sec; 0.936 sec elapsed |
| 8K context | 26 prompt tokens; 30 generated tokens; 35.03 generated tokens/sec; 0.907 sec elapsed |
| IntelliJ Python plugin | JetBrains Python Community Edition 263.9005.84 loaded after restart; project SDK resolves to `.venv/bin/python` |
| IntelliJ Python SDK | IDE log confirms SDK update and Python skeleton/package scans for Python 3.9.6 |
| IntelliJ log note | One error was logged while loading an optional Python import-ranking ML model component; Python plugin startup, SDK resolution, and skeleton/package scans continued |

The benchmark measures short-prompt warm inference at two configured context ceilings. It does not prove that a full 4K/8K token prompt fits comfortably, and it is not a quality comparison. Model loading was already complete for these runs. Rerun on the target Mac if the service or model is updated.

## Learning notes

The first infrastructure check separates a present executable from a working service: Ollama was verified through its API, and model inventory was queried after the service started. The Python venv keeps project dependencies separate from macOS's system Python. A 4B quantized model used about 35–36 generated tokens/sec in the short-prompt warm check on this host.
