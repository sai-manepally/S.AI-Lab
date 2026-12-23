import io
import json
import sys
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError


PROJECT_DIR = Path(__file__).resolve().parents[1] / "projects" / "personal-ai-assistant"
sys.path.insert(0, str(PROJECT_DIR))

from assistant import ChatSession, OllamaClient  # noqa: E402


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()


def fake_response(content="A tested answer."):
    body = json.dumps({"message": {"role": "assistant", "content": content}}).encode()
    return FakeResponse(body)


def test_client_posts_non_streaming_local_chat_request():
    with patch("assistant.urlopen", return_value=fake_response()) as open_url:
        client = OllamaClient(model="qwen3.5:4b", context_size=8192)
        answer = client.chat([{"role": "user", "content": "hello"}])

    request = open_url.call_args.args[0]
    payload = json.loads(request.data)
    assert request.full_url == "http://127.0.0.1:11434/api/chat"
    assert payload["model"] == "qwen3.5:4b"
    assert payload["stream"] is False
    assert payload["think"] is False
    assert payload["options"]["num_ctx"] == 8192
    assert answer == "A tested answer."


def test_session_appends_user_and_assistant_messages():
    client = OllamaClient()
    with patch.object(client, "chat", return_value="Hello back.") as chat:
        session = ChatSession(client)
        assert session.reply("Hello") == "Hello back."

    chat.assert_called_once_with(
        [
            {"role": "system", "content": session.system_message},
            {"role": "user", "content": "Hello"},
        ]
    )
    assert session.messages[-1] == {"role": "assistant", "content": "Hello back."}


def test_session_removes_failed_user_turn():
    client = OllamaClient()
    session = ChatSession(client)
    with patch.object(client, "chat", side_effect=URLError("offline")):
        try:
            session.reply("This should not remain")
        except URLError:
            pass
        else:
            raise AssertionError("expected the local API error to be raised")

    assert session.messages == [{"role": "system", "content": session.system_message}]


def test_clear_keeps_only_system_message():
    client = OllamaClient()
    session = ChatSession(client)
    session.messages.append({"role": "user", "content": "private prompt"})

    session.clear()

    assert session.messages == [{"role": "system", "content": session.system_message}]
