"""The speed test: how fast a model reads a prompt and writes its answer."""

import time
import uuid
from statistics import median

from bench.client import Client
from local_llm import gpu
from local_llm.server import LLAMA_CPP

SOURCE = LLAMA_CPP / "tools/server/server-context.cpp"
SOURCE_CHARACTERS = 14000
OUTPUT_TOKENS = 300
RUNS = 8  # a drafter guesses some text much better than other text, so single runs vary a lot
COOL_ENOUGH = 76  # °C


def run(client: Client) -> dict:
    measure(client)  # warm-up
    wait_until_cool()
    runs = [measure(client) for _ in range(RUNS)]
    return {
        "prompt_tokens": runs[0]["prompt_tokens"],
        "reading_tps": round(median(run["reading_tps"] for run in runs)),
        "writing_tps": round(median(run["writing_tps"] for run in runs), 1),
        "writing_runs": [round(run["writing_tps"]) for run in runs],
        "vram_mib": gpu.query("memory.used"),
    }


def measure(client: Client) -> dict:
    code = SOURCE.read_text()[:SOURCE_CHARACTERS]
    # The random first line keeps the server from reusing an earlier prompt.
    prompt = (
        f"[{uuid.uuid4()}]\nHere is part of a C++ file:\n```cpp\n{code}\n```\n"
        "Write a Python module that models the main data structures above as dataclasses "
        "with type hints and docstrings, plus unit tests."
    )
    started = time.perf_counter()
    arrivals = []
    for event in client.stream([{"role": "user", "content": prompt}], max_tokens=OUTPUT_TOKENS):
        usage = event.get("usage")
        if any(has_text(choice["delta"]) for choice in event.get("choices", [])):
            arrivals.append(time.perf_counter())
    first, last = arrivals[0], arrivals[-1]
    return {
        "prompt_tokens": usage["prompt_tokens"],
        "reading_tps": usage["prompt_tokens"] / (first - started),
        "writing_tps": (usage["completion_tokens"] - 1) / (last - first),
    }


def has_text(delta: dict) -> bool:
    return any(delta.get(key) for key in ("content", "reasoning_content", "reasoning"))


def wait_until_cool(timeout: int = 30) -> None:
    deadline = time.monotonic() + timeout
    while gpu.query("temperature.gpu") > COOL_ENOUGH and time.monotonic() < deadline:
        time.sleep(1)
