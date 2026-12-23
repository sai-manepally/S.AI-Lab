# Personal Local AI Assistant

## First slice

A small command-line chat that sends requests to the Ollama service on `127.0.0.1`. It uses the local `qwen3.5:4b` model by default and keeps the conversation in process memory only. It does not save prompts, call cloud APIs, read files, or run tools.

## Run

From the repository root:

```bash
.venv/bin/python projects/personal-ai-assistant/assistant.py
```

The default context is 4K. To try the other measured context setting:

```bash
.venv/bin/python projects/personal-ai-assistant/assistant.py --context 8192
```

Commands: `/help`, `/clear`, `/exit`.

Requirements: Ollama running locally with `qwen3.5:4b` available. Python uses only the standard library.

## Design

- `OllamaClient` sends a non-streaming chat request to the fixed loopback API endpoint.
- `ChatSession` owns an in-memory system/user/assistant message list and rolls back a user turn if the API request fails.
- The CLI provides basic chat controls and shows local API errors without writing the conversation to disk.

## Tests

From the repository root:

```bash
.venv/bin/python -m pytest -q
```

The tests mock the HTTP response for deterministic coverage of request settings, conversation history, clearing, and failure recovery.
