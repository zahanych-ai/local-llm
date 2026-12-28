"""Start and stop one llama-server, which keeps running in the background."""

import json
import os
import signal
import subprocess
import tempfile
import time
import urllib.request
from collections.abc import Iterable
from contextlib import contextmanager
from pathlib import Path

from local_llm import gpu
from local_llm.models import Model

LLAMA_CPP = Path(os.environ.get("LLAMA_CPP", Path.home() / ".local/share/llama.cpp"))
BINARY = LLAMA_CPP / "build131/bin/llama-server"

PORT = 8090
URL = f"http://127.0.0.1:{PORT}/v1"
HEALTH_URL = f"http://127.0.0.1:{PORT}/health"
LOAD_TIMEOUT = 180
STOP_TIMEOUT = 20

RUNTIME = Path(os.environ.get("XDG_RUNTIME_DIR", tempfile.gettempdir())) / "local-llm"
STATE = RUNTIME / "state.json"
LOG = RUNTIME / "server.log"


class ServerError(Exception):
    """The server cannot be started. The message says why."""


def start(
    model: Model,
    context: int,
    slots: int = 1,
    effort: str = "medium",
    args: Iterable[str] = (),
) -> None:
    """Load a model and return once it answers requests."""
    if running() or _healthy():
        raise ServerError(f"a server is already using port {PORT}.")
    free = gpu.query("memory.free")
    if free < model.vram_mib:
        raise ServerError(f"it needs {model.vram_mib} MiB of GPU memory, but only {free} is free.")

    command = [str(BINARY), *model.server_args(), "-ngl", "99", "-fa", "on", "--jinja"]
    command += ["-np", str(slots), "-c", str(context), "--reasoning-effort", effort]
    command += ["--host", "127.0.0.1", "--port", str(PORT), "--cors-origins", "localhost"]
    command += ["--alias", model.name, *args]

    RUNTIME.mkdir(exist_ok=True)
    with LOG.open("wb") as log:
        process = subprocess.Popen(
            command, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True
        )
    STATE.write_text(json.dumps({"pid": process.pid, "model": model.name, "effort": effort}))

    deadline = time.monotonic() + LOAD_TIMEOUT
    while process.poll() is None and time.monotonic() < deadline:
        if _healthy():
            return
        time.sleep(0.5)
    stop()
    raise ServerError(f"the model did not load. End of the log:\n{log_tail(5)}")


def running() -> dict | None:
    """Return the state of our server, or None if it is not running."""
    try:
        state = json.loads(STATE.read_text())
        command = Path(f"/proc/{state['pid']}/cmdline").read_bytes()
    except (OSError, ValueError):
        return None
    return state if b"llama-server" in command else None


def stop() -> bool:
    """Stop our server and wait until its GPU memory is free. Return False if none was running."""
    state = running()
    if not state:
        return False
    os.kill(state["pid"], signal.SIGTERM)
    deadline = time.monotonic() + STOP_TIMEOUT
    while running():
        if time.monotonic() > deadline:
            os.kill(state["pid"], signal.SIGKILL)
        time.sleep(0.1)
    return True


@contextmanager
def serving(*args, **options):
    """Run a model for the length of a with block. Takes the same arguments as start()."""
    start(*args, **options)
    try:
        yield
    finally:
        stop()


def log_tail(lines: int) -> str:
    return "\n".join(LOG.read_text(errors="replace").splitlines()[-lines:])


def _healthy() -> bool:
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=2) as response:
            return response.status == 200
    except OSError:
        return False
