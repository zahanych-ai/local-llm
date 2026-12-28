"""Test a model from models.toml and add the result to results/.

python3 -m bench coding muse --effort high --seed 2
python3 -m bench speed muse --context 65536 --slots 1
python3 -m bench speed muse -- --spec-draft-n-max 4         extra llama-server settings after --
python3 -m bench coding qwen4 --engine strata --url http://127.0.0.1:8095/v1
"""

import argparse
import json
import signal
import sys
from contextlib import nullcontext
from pathlib import Path

from bench import coding, sandbox, speed
from bench.client import Client
from local_llm import gpu, server
from local_llm.models import load_model, model_names

RESULTS = Path(__file__).parents[1] / "results"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python3 -m bench",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("test", choices=["coding", "speed"])
    parser.add_argument("model", choices=model_names())
    parser.add_argument("--effort", choices=["low", "medium", "high", "xhigh"], default="low")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--token-limit", type=int, default=24000, help="output tokens per request")
    parser.add_argument("--slots", type=int, help="requests at once")
    parser.add_argument("--context", type=int, help="tokens shared by all slots")
    parser.add_argument("--url", help="use a server that is already running")
    parser.add_argument("--engine", default="llama.cpp", help="name of the engine behind --url")
    parser.add_argument("server_args", nargs="*", help="extra llama-server settings, after --")
    return parser.parse_args()


def main() -> None:
    signal.signal(signal.SIGTERM, lambda *_: sys.exit("Stopped."))  # so that with blocks clean up
    args = parse_args()
    model = load_model(args.model)
    slots, context = args.slots or model.slots, args.context or model.context
    if args.test == "coding" and args.token_limit >= context // slots:
        sys.exit(f"Each slot has {context // slots} tokens, too few for --token-limit.")
    sandbox.check()

    serving = (
        nullcontext() if args.url else server.serving(model, context, slots, args=args.server_args)
    )
    options = {**model.sampling, "seed": args.seed, "reasoning_effort": args.effort}

    with gpu.turn(), serving:
        client = Client.connect(args.url or server.URL, options)
        if args.test == "coding":
            measured = {"token_limit": args.token_limit}
            measured |= coding.run(client, slots, args.token_limit)
        else:
            measured = speed.run(client)

    setup = {
        "model": model.name,
        "engine": args.engine,
        "effort": args.effort,
        "seed": args.seed,
        "slots": slots,
        "context": context,
        "server_args": args.server_args,
    }
    line = json.dumps(setup | measured)
    with (RESULTS / f"{args.test}.jsonl").open("a") as results:
        results.write(line + "\n")
    print(line)


if __name__ == "__main__":
    try:
        main()
    except (server.ServerError, sandbox.SandboxError) as error:
        sys.exit(f"Not started: {error}")
