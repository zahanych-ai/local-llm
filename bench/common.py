"""What both kinds of coding task share."""

from dataclasses import dataclass
from pathlib import Path

TASKS = Path(__file__).parents[1] / "tasks"


@dataclass(frozen=True)
class Result:
    task: str
    passed: bool
    tokens: int
    seconds: float
    error: str
    answer: str | list[dict]  # the module, or the whole conversation of the repository task
