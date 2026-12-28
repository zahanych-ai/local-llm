"""Ask nvidia-smi about the GPU, and take turns on it with other programs."""

import fcntl
import subprocess
from contextlib import contextmanager

LOCK = "/tmp/gpu0.lock"  # other jobs can take turns with: flock /tmp/gpu0.lock <command>


def query(field: str) -> int:
    """Read one number, such as memory.free (MiB) or temperature.gpu (°C)."""
    command = ["nvidia-smi", f"--query-gpu={field}", "--format=csv,noheader,nounits"]
    return int(subprocess.run(command, capture_output=True, text=True, check=True).stdout)


@contextmanager
def turn():
    """Wait for the GPU, then keep other jobs that use the lock off it."""
    with open(LOCK, "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield
