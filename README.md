# local-llm

A local coding model for one laptop, and the benchmark that chose it.

The laptop has an RTX 5080 with 16 GB of memory. The best model that fits is **Muse Glimmer 1.5 30B in 3-bit, on llama.cpp**. It passed 6 or 7 of 7 coding tasks at high effort, writes about 67 tokens per second and has 128K tokens of context. All measurements are in [results](results/README.md).

## Use it

```bash
local-llm vibe              # open Mistral Vibe with the model, loading it if needed
local-llm claude            # or Claude Code
local-llm start high        # load it at high effort: slower, but better on hard problems
local-llm stop              # free the GPU
```

Other tools can connect to `http://127.0.0.1:8090/v1` with the model name `muse`. The server accepts connections from this computer only. Vibe and Claude Code keep separate settings for it in `~/.config/local-llm`, so their normal settings stay as they are.

## Set it up

You need Linux, an NVIDIA GPU with 16 GB, and Python 3.12 or newer. There are no Python packages to install.

1. Build llama.cpp with CUDA 13.1. CUDA 13.2 [breaks this model](https://github.com/ggml-org/llama.cpp/issues/33751).

   ```bash
   git clone https://github.com/ggml-org/llama.cpp ~/.local/share/llama.cpp
   cd ~/.local/share/llama.cpp
   git checkout 3c13a6e        # the version tested here
   cmake -B build131 -DCMAKE_BUILD_TYPE=Release -DGGML_CUDA=ON -DLLAMA_BUILD_UI=OFF -DLLAMA_BUILD_MTMD=OFF \
     -DCMAKE_CUDA_COMPILER=/usr/local/cuda-13.1/bin/nvcc -DCUDAToolkit_ROOT=/usr/local/cuda-13.1
   cmake --build build131 --target llama-server -j 8
   ```

2. Download the model and its drafter, 15 GB in total.

   ```bash
   uvx --from huggingface_hub hf download ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF \
     Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_S.gguf dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf
   ```

3. From this folder, put the command on your path.

   ```bash
   ln -s "$PWD/local-llm" ~/.local/bin/local-llm
   ```

## Test another model

Add its files and settings to [models.toml](local_llm/models.toml), then run:

```bash
python3 -m bench coding muse --effort high --seed 2     # seven coding tasks, scored by hidden tests
python3 -m bench speed muse                             # reading and writing speed
python3 -m bench speed muse -- --spec-draft-n-max 4     # any llama-server setting can follow --
python3 -m bench coding qwen4 --engine strata --url http://127.0.0.1:8095/v1     # another engine
```

Each run adds a line to `results/`, and everything the model wrote goes to `runs/`. The code that models write runs in a sandbox without network or home folder, which needs `bubblewrap`. A benchmark holds `/tmp/gpu0.lock` while it runs, so other GPU jobs can take turns with `flock /tmp/gpu0.lock <command>`.

## How it is organised

```
local-llm         the command
local_llm/        everyday use
  cli.py            start, stop, status, log, vibe, claude
  server.py         starts and stops llama-server
  models.toml       files and settings of every model tested, read by models.py
  tools.py          opens Vibe and Claude Code with the local model
  gpu.py            GPU memory, temperature and turns
bench/            the benchmark; it uses local_llm, never the other way round
  __main__.py       runs one test and saves the result
  coding.py         runs all seven tasks and counts the passes
  single_task.py    six tasks: write one module
  repo_task.py      one task: repair a small repository with tools
  speed.py          reading and writing speed
  common.py         what both kinds of task share
  client.py         talks to any server with an OpenAI-style API
  sandbox.py        runs code written by a model
tasks/            one folder per task: prompt, hidden tests and a reference solution
results/          every measurement, and what it showed
tests/            checks the benchmark itself, without a model or GPU
```

Before committing, run `python3 -m unittest`. It takes about a second and checks that every reference solution passes and every empty one fails.

Don't edit a `prompt.md` or anything in `tasks/repo_fix/repo`. The models saw those files exactly as they are, so new scores would no longer compare with the old ones.
