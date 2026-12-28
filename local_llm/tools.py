"""Open coding tools with the local model, leaving their normal settings alone."""

import os
import shutil
from pathlib import Path

from local_llm.server import PORT

CONFIG = Path.home() / ".config/local-llm"
VIBE_SETTINGS = Path(__file__).with_name("vibe.toml")

CLAUDE_MODEL_VARIABLES = (
    "ANTHROPIC_MODEL",
    "ANTHROPIC_DEFAULT_FABLE_MODEL",
    "ANTHROPIC_DEFAULT_OPUS_MODEL",
    "ANTHROPIC_DEFAULT_SONNET_MODEL",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL",
    "CLAUDE_CODE_SUBAGENT_MODEL",
)


def vibe(args: list[str]) -> None:
    home = CONFIG / "vibe"
    home.mkdir(parents=True, exist_ok=True)
    if not (home / "config.toml").exists():
        shutil.copy(VIBE_SETTINGS, home / "config.toml")
    os.execvpe("vibe", ["vibe", *args], {**os.environ, "VIBE_HOME": str(home)})


def claude(args: list[str]) -> None:
    home = CONFIG / "claude"
    home.mkdir(parents=True, exist_ok=True)
    environment = {
        **os.environ,
        **dict.fromkeys(CLAUDE_MODEL_VARIABLES, "muse"),
        "CLAUDE_CONFIG_DIR": str(home),
        "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{PORT}",
        "ANTHROPIC_AUTH_TOKEN": "local",
        "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "100000",
        "CLAUDE_CODE_MAX_OUTPUT_TOKENS": "24000",
        "CLAUDE_CODE_ATTRIBUTION_HEADER": "0",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    }
    environment.pop("ANTHROPIC_API_KEY", None)
    os.execvpe("claude", ["claude", *args], environment)
