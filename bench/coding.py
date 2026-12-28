"""The coding test: six single-file tasks and one repository to repair."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError

from bench import repo_task, single_task
from bench.client import Client
from bench.common import Result

ANSWERS = Path(__file__).parents[1] / "runs/answers.jsonl"  # everything the models wrote


def run(client: Client, slots: int, token_limit: int) -> dict:
    jobs = [(single_task.solve, task) for task in single_task.load_all()]
    jobs.append((repo_task.solve, repo_task.load()))

    pool = ThreadPoolExecutor(slots)
    try:
        futures = [pool.submit(attempt, solve, client, task, token_limit) for solve, task in jobs]
        results = [future.result() for future in futures]
    finally:
        pool.shutdown(wait=False, cancel_futures=True)

    ANSWERS.parent.mkdir(exist_ok=True)
    with ANSWERS.open("a") as answers:
        for result in results:
            answers.write(json.dumps({"model": client.model, **client.options, **vars(result)}))
            answers.write("\n")
    return {
        "passed": sum(result.passed for result in results),
        "total": len(results),
        "output_tokens": sum(result.tokens for result in results),
        "failed": [result.task for result in results if not result.passed],
    }


def attempt(solve, client: Client, task, token_limit: int) -> Result:
    """Count a request that the server refuses, such as a full context, as a failed task.

    Any other error, such as a crashed server, stops the whole run, because it says nothing
    about the model.
    """
    try:
        return solve(client, task, token_limit)
    except HTTPError as error:
        return Result(task.name, False, 0, 0.0, str(error), "")
