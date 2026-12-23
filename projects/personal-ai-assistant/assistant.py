"""A private, in-memory command-line chat backed by local Ollama."""

from __future__ import annotations

import argparse
import json
from typing import Any
from urllib.request import Request, urlopen


OLLAMA_CHAT_URL = "http://127.0.0.1:11434/api/chat"
DEFAULT_MODEL = "qwen3.5:4b"
SYSTEM_MESSAGE = (
    "You are a helpful personal assistant running locally. Be clear and practical. "
    "If you are unsure, say so. Do not claim to have performed actions you did not perform."
)


class OllamaClient:
    """Small standard-library client restricted to the local Ollama endpoint."""

    def __init__(self, model: str = DEFAULT_MODEL, context_size: int = 4096, timeout: int = 180):
        self.model = model
        self.context_size = context_size
        self.timeout = timeout

    def chat(self, messages: list[dict[str, str]]) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "think": False,
            "options": {
                "num_ctx": self.context_size,
                "num_predict": 512,
                "temperature": 0.2,
            },
        }
        request = Request(
            OLLAMA_CHAT_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=self.timeout) as response:
            result: dict[str, Any] = json.load(response)

        message = result.get("message")
        if not isinstance(message, dict) or not isinstance(message.get("content"), str):
            raise ValueError("Ollama returned a response without message content")
        return message["content"].strip()


class ChatSession:
    """Conversation state kept in memory for one CLI process."""

    def __init__(self, client: OllamaClient, system_message: str = SYSTEM_MESSAGE):
        self.client = client
        self.system_message = system_message
        self.messages: list[dict[str, str]] = [{"role": "system", "content": system_message}]

    def reply(self, user_text: str) -> str:
        self.messages.append({"role": "user", "content": user_text})
        try:
            answer = self.client.chat(list(self.messages))
        except Exception:
            self.messages.pop()
            raise
        self.messages.append({"role": "assistant", "content": answer})
        return answer

    def clear(self) -> None:
        self.messages = [{"role": "system", "content": self.system_message}]


def run_cli(session: ChatSession) -> None:
    print("Sai AI Lab local assistant. Type /help for commands; /exit to quit.")
    while True:
        try:
            user_text = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSession ended. Conversation history was kept only in memory.")
            return

        if not user_text:
            continue
        if user_text in {"/exit", "/quit"}:
            print("Session ended. Conversation history was kept only in memory.")
            return
        if user_text == "/help":
            print("Commands: /help, /clear, /exit. Chat history is not saved to disk.")
            continue
        if user_text == "/clear":
            session.clear()
            print("Conversation cleared.")
            continue

        try:
            print("assistant> " + session.reply(user_text))
        except Exception as exc:
            print("assistant> Local Ollama request failed: " + str(exc))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=DEFAULT_MODEL, help="model already available in local Ollama")
    parser.add_argument("--context", type=int, choices=(4096, 8192), default=4096)
    args = parser.parse_args()
    run_cli(ChatSession(OllamaClient(model=args.model, context_size=args.context)))


if __name__ == "__main__":
    main()
