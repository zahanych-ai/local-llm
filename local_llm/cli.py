"""local-llm: a local coding model for this laptop.

local-llm start [low|medium|high|xhigh]   load the model (default effort: low)
local-llm vibe [args]                     open Mistral Vibe with it
local-llm claude [args]                   open Claude Code with it
local-llm status                          show what is running
local-llm log                             show the end of the server log
local-llm stop                            stop it and free the GPU
"""

import sys

from local_llm import server, tools
from local_llm.models import load_model

EFFORTS = ("low", "medium", "high", "xhigh")
CONTEXT = 131072
# The 8-bit KV cache is smaller and faster at this size. The two limits keep RAM free.
MEMORY_ARGS = ["-ctk", "q8_0", "-ctv", "q8_0", "--cache-ram", "2048", "--ctx-checkpoints", "8"]


def start(effort="low"):
    if effort not in EFFORTS:
        sys.exit(f"Effort must be one of: {', '.join(EFFORTS)}.")
    if server.running():
        print("Already running. To change the effort, run local-llm stop first.")
    else:
        server.start(load_model("muse"), CONTEXT, effort=effort, args=MEMORY_ARGS)
    status()


def status():
    state = server.running()
    if state:
        print(f"Running: {state['model']} at {server.URL}, effort {state['effort']}.")
    else:
        print("Not running.")


def stop():
    print("Stopped, GPU freed." if server.stop() else "Not running.")


def log():
    print(server.log_tail(40))


def open_tool(launch, args):
    if not server.running():
        start()
    launch(args)


def main():
    command, *args = sys.argv[1:] or ["status"]
    try:
        match command, args:
            case "start", [] | [_]:
                start(*args)
            case "vibe", _:
                open_tool(tools.vibe, args)
            case "claude", _:
                open_tool(tools.claude, args)
            case "status", []:
                status()
            case "log", []:
                log()
            case "stop", []:
                stop()
            case _:
                sys.exit(__doc__)
    except server.ServerError as error:
        sys.exit(f"Not started: {error}")
