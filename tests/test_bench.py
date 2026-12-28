"""Check the benchmark itself, without a model or a GPU: python3 -m unittest"""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from bench import repo_task, single_task
from bench.client import Reply
from local_llm.models import load_model, model_names


class SingleTasksTest(unittest.TestCase):
    def test_references_pass_and_empty_answers_fail(self):
        for task in single_task.load_all():
            with self.subTest(task.name):
                passed, output = single_task.check(task, task.reference)
                self.assertTrue(passed, output)
                self.assertFalse(single_task.check(task, "")[0])

    def test_extracts_the_longest_block(self):
        text = "```python\nshort\n```\nand\n```py\nlonger code\n```"
        self.assertEqual(single_task.extract_code(text), "longer code\n")


class ScriptedClient:
    """Stands in for a model: makes the given tool calls, then stops."""

    def __init__(self, calls):
        self.calls = [
            {"id": str(number), "function": {"name": name, "arguments": json.dumps(arguments)}}
            for number, (name, arguments) in enumerate(calls)
        ]

    def chat(self, messages, **options):
        calls, self.calls = self.calls[:1], self.calls[1:]
        return Reply({"role": "assistant", "tool_calls": calls}, "stop", tokens=1, seconds=0.0)


class RepoTaskTest(unittest.TestCase):
    def solve(self, *calls):
        return repo_task.solve(ScriptedClient(calls), repo_task.load(), token_limit=100)

    def reference_calls(self):
        reference = repo_task.load().reference
        for file in sorted(reference.rglob("*.py")):
            path = str(file.relative_to(reference))
            yield "write_file", {"path": path, "content": file.read_text()}

    def test_reference_passes(self):
        result = self.solve(*self.reference_calls(), ("run_tests", {}))
        self.assertTrue(result.passed, result.error)
        self.assertIn("OK", result.answer[-2]["content"])

    def test_unchanged_repo_fails(self):
        self.assertFalse(self.solve().passed)

    def test_editing_the_tests_fails(self):
        edit = ("write_file", {"path": "tests.py", "content": ""})
        self.assertFalse(self.solve(*self.reference_calls(), edit).passed)

    def test_tool_errors_go_back_to_the_model(self):
        with tempfile.TemporaryDirectory() as name:
            workspace = repo_task.Workspace(Path(name))
            shutil.copytree(repo_task.load().repo, name, dirs_exist_ok=True)
            outside = {"name": "read_file", "arguments": '{"path": "../secret"}'}
            unclear = {"path": "inventory/store.py", "old": "self", "new": "this"}
            unclear = {"name": "edit_file", "arguments": json.dumps(unclear)}
            for call, error in [(outside, "outside repo"), (unclear, "times")]:
                answer = workspace.answer({"id": "1", "function": call})
                self.assertIn(error, answer["content"])


class ModelsTest(unittest.TestCase):
    def test_settings_load(self):
        for name in model_names():
            self.assertIn("-m", load_model(name).files)


if __name__ == "__main__":
    unittest.main()
