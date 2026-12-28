"""Single-file tasks: the model writes one module, and hidden tests check it."""

import re
import tempfile
from dataclasses import dataclass
from pathlib import Path

from bench import sandbox
from bench.client import Client
from bench.common import TASKS, Result

FORMAT = (
    "Python 3.12, standard library only. "
    "Reply with one complete module in a single ```python block."
)


@dataclass(frozen=True)
class SingleTask:
    name: str
    prompt: str
    test: str
    reference: str


def load_all() -> list[SingleTask]:
    return [
        SingleTask(
            name=folder.name,
            prompt=(folder / "prompt.md").read_text().strip(),
            test=(folder / "test.py").read_text(),
            reference=(folder / "reference.py").read_text(),
        )
        for folder in sorted(TASKS.iterdir())
        if (folder / "test.py").exists()
    ]


def solve(client: Client, task: SingleTask, token_limit: int) -> Result:
    messages = [{"role": "user", "content": f"{task.prompt}\n\n{FORMAT}"}]
    reply = client.chat(messages, max_tokens=token_limit)
    code = extract_code(reply.message.get("content") or "")
    if code:
        passed, output = check(task, code)
    else:
        passed, output = False, f"no code, finish reason: {reply.finish_reason}"
    error = "" if passed else output[-300:]
    return Result(task.name, passed, reply.tokens, reply.seconds, error, code)


def extract_code(text: str) -> str:
    """Return the longest Python code block."""
    blocks = re.findall(r"```(?:python|py)?\n(.*?)```", text, re.DOTALL)
    return max(blocks, key=len, default="")


def check(task: SingleTask, code: str) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        (folder / "solution.py").write_text(code)
        (folder / "test.py").write_text(task.test)
        return sandbox.run_python(folder, "test.py")
