"""A small client for servers that speak the OpenAI chat API."""

import json
import time
import urllib.request
from collections.abc import Iterator
from dataclasses import dataclass

TIMEOUT = 1800


@dataclass(frozen=True)
class Reply:
    message: dict
    finish_reason: str
    tokens: int
    seconds: float


@dataclass(frozen=True)
class Client:
    url: str
    model: str
    options: dict  # sent with every request

    @classmethod
    def connect(cls, url: str, options: dict) -> "Client":
        """Use the first model the server offers."""
        with urllib.request.urlopen(f"{url}/models", timeout=10) as response:
            return cls(url, json.load(response)["data"][0]["id"], options)

    def chat(self, messages: list[dict], **options) -> Reply:
        started = time.monotonic()
        with self._post(messages, options) as response:
            reply = json.load(response)
        choice = reply["choices"][0]
        return Reply(
            message=choice["message"],
            finish_reason=choice["finish_reason"],
            tokens=reply["usage"]["completion_tokens"],
            seconds=time.monotonic() - started,
        )

    def stream(self, messages: list[dict], **options) -> Iterator[dict]:
        """Yield the server's events as they arrive. The last one holds the token counts."""
        options |= {"stream": True, "stream_options": {"include_usage": True}}
        with self._post(messages, options) as response:
            for line in response:
                if line.startswith(b"data: ") and b"[DONE]" not in line:
                    event = json.loads(line.removeprefix(b"data: "))
                    if "error" in event:
                        raise RuntimeError(event["error"])
                    yield event

    def _post(self, messages: list[dict], options: dict):
        body = {"model": self.model, "messages": messages, **self.options, **options}
        headers = {"Content-Type": "application/json"}
        request = urllib.request.Request(
            f"{self.url}/chat/completions", json.dumps(body).encode(), headers
        )
        return urllib.request.urlopen(request, timeout=TIMEOUT)
