"""Run code written by a model in bubblewrap: no network, no home folder, read-only system."""

import shlex
import subprocess
from pathlib import Path

TIMEOUT = 40
BWRAP = shlex.split("""
    bwrap --unshare-all --die-with-parent
    --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin
    --proc /proc --dev /dev --tmpfs /tmp
    --setenv PYTHONDONTWRITEBYTECODE 1 --chdir /w
""")


class SandboxError(Exception):
    """The sandbox does not work here, so every test would fail whatever the model wrote."""


def run_python(folder: Path, *args: str) -> tuple[bool, str]:
    """Run Python inside the folder. Return whether it succeeded, and the end of its output."""
    command = [*BWRAP, "--bind", str(folder), "/w", "/usr/bin/python3", *args]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    return result.returncode == 0, (result.stdout + result.stderr)[-3000:]


def check() -> None:
    works, output = run_python(Path(__file__).parent, "-c", "pass")
    if not works:
        raise SandboxError(f"bubblewrap does not work here: {output}")
