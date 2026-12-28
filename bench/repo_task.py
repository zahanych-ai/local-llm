"""The repository task: the model repairs a small project with tools, and hidden tests check it."""

import json
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

from bench import sandbox
from bench.client import Client
from bench.common import TASKS, Result

MAX_TURNS = 30


@dataclass(frozen=True)
class RepoTask:
    name: str
    prompt: str
    repo: Path
    hidden_tests: Path
    reference: Path


def load() -> RepoTask:
    folder = TASKS / "repo_fix"
    return RepoTask(
        name=folder.name,
        prompt=(folder / "prompt.md").read_text().strip(),
        repo=folder / "repo",
        hidden_tests=folder / "hidden_tests.py",
        reference=folder / "reference",
    )


def solve(client: Client, task: RepoTask, token_limit: int) -> Result:
    messages = [{"role": "user", "content": task.prompt}]
    tokens, seconds = 0, 0.0
    with tempfile.TemporaryDirectory() as name:
        workspace = Workspace(Path(name))
        shutil.copytree(task.repo, workspace.root, dirs_exist_ok=True)
        for _ in range(MAX_TURNS):
            reply = client.chat(messages, tools=TOOLS, max_tokens=token_limit)
            tokens, seconds = tokens + reply.tokens, seconds + reply.seconds
            messages.append(reply.message)
            calls = reply.message.get("tool_calls")
            if not calls:
                break
            messages += [workspace.answer(call) for call in calls]
        passed, output = check(task, workspace.root)
    return Result(task.name, passed, tokens, seconds, "" if passed else output[-300:], messages)


def check(task: RepoTask, root: Path) -> tuple[bool, str]:
    """Run the visible and the hidden tests. Editing the visible ones counts as a failure."""
    if (root / "tests.py").read_text() != (task.repo / "tests.py").read_text():
        return False, "the model edited tests.py"
    shutil.copy(task.hidden_tests, root)
    return sandbox.run_python(root, "-m", "unittest", "tests", "hidden_tests")


def tool(name: str, description: str, *parameters: str) -> dict:
    schema = {
        "type": "object",
        "properties": {parameter: {"type": "string"} for parameter in parameters},
        "required": list(parameters),
    }
    function = {"name": name, "description": description, "parameters": schema}
    return {"type": "function", "function": function}


TOOLS = [
    tool("list_files", "List all files"),
    tool("read_file", "Read a file", "path"),
    tool(
        "edit_file",
        "Replace one exact, unique occurrence of old with new in a file",
        *("path", "old", "new"),
    ),
    tool("write_file", "Create or overwrite a file", "path", "content"),
    tool("run_tests", "Run the test suite"),
]


class Workspace:
    """The tools the model can call, limited to one folder."""

    def __init__(self, root: Path):
        self.root = root.resolve()

    def answer(self, call: dict) -> dict:
        """Carry out one tool call. Errors go back to the model as text."""
        name, arguments = call["function"]["name"], call["function"]["arguments"]
        try:
            if name not in {tool["function"]["name"] for tool in TOOLS}:
                raise ValueError("unknown tool")
            output = getattr(self, name)(**json.loads(arguments or "{}"))
        except Exception as error:
            output = f"error: {error!r}"
        return {"role": "tool", "tool_call_id": call["id"], "content": output or "(empty)"}

    def list_files(self) -> str:
        files = (path for path in self.root.rglob("*") if path.is_file())
        return "\n".join(sorted(str(path.relative_to(self.root)) for path in files))

    def read_file(self, path: str) -> str:
        return self._resolve(path).read_text()

    def edit_file(self, path: str, old: str, new: str) -> str:
        file = self._resolve(path)
        text = file.read_text()
        if text.count(old) != 1:
            return f"error: old text found {text.count(old)} times"
        file.write_text(text.replace(old, new))
        return "ok"

    def write_file(self, path: str, content: str) -> str:
        file = self._resolve(path)
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content)
        return "ok"

    def run_tests(self) -> str:
        return sandbox.run_python(self.root, "tests.py")[1]

    def _resolve(self, path: str) -> Path:
        file = (self.root / path.lstrip("/")).resolve()
        if not file.is_relative_to(self.root):
            raise ValueError("path outside repo")
        return file
