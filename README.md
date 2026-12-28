<h1 align="center">Coding model for a laptop</h1>

<p align="center">Which AI model writes the best code on a 16 GB graphics card, and what each choice costs</p>

<p align="center"><b>Muse did 6 of 7 coding tasks right in every run, Inkling and Qwen4 only 2.<br />It is also slower: 71 tokens a second, against 140 for Inkling and 150 for Qwen4.<br />Seven tasks are few: luck alone gives such a lead in 1 of 8 tests.</b></p>

<p align="center">
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.12+-blue" alt="Python 3.12 or newer" /></a>
  <a href="https://github.com/ggml-org/llama.cpp"><img src="https://img.shields.io/badge/llama.cpp-b13731-blue" alt="llama.cpp b13731" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License" /></a>
</p>

> [!TIP]
> `local-llm vibe` loads the winner and opens a coding assistant with it. The
> [setup](#commands) takes a build of llama.cpp and a download of 15 GB.

![The runs of four models at high effort or more on llama.cpp and the same seven tasks, right or wrong: Muse has 6 of 7 tasks right in all three runs, Inkling 2 Mini 2 in three runs, and Qwen4 2 in three runs, in both sizes](docs/runs.png)

## Aims

A model that runs on your own computer costs no fee, and no code has to leave the
house. The project has two aims.

- **Count what holds every time.** A model that is right most of the time still
  needs somebody who checks everything. So a task counts here only if it is right
  in every run.
- **Show what each choice is worth.** The model, its compression, the engine that
  runs it and the effort it may spend all promise something. We measure each one on
  the same tasks.

The choice of the model mattered most. A larger file of the same model did not help,
and we say so.

## How it works

The model gets seven tasks. In six it writes one Python module, for example a cache
or a parser. In the seventh it repairs a small broken project with tools, such as
reading and editing files. Hidden tests decide whether a task is done, in a sandbox
without network. The models are:

- **Muse.** Muse Glimmer 1.5 30B in 3-bit, with a small second model that guesses
  ahead and makes it faster.
- **Inkling.** Inkling 2 Mini 26B-A3B in 3-bit, with such a helper too. The size is not
  part of its official name.
- **Qwen4.** Qwen4 35B-A3B in 3-bit, with a helper too.
- **Qwen4, larger file.** The same model in 4.5-bit. Part of it does not fit on the
  graphics card and runs on the processor.

In a size such as 26B-A3B, the first number is all weights of the model, in billions. The
second is those that it uses for each token. Muse uses all of its weights every time,
which makes it slower. The names are rounded, so the table below gives the
weights counted in the files.

An inference engine is the program that runs a model. We chose llama.cpp because it is the
simplest to set up, and tried three others: Strata, Magnitude and Seppia.

The results are for `high` effort or `xhigh`, unless a line says `low`. When Inkling and
Qwen4 ran into the limit of 24,000 tokens for an answer, it was doubled to 48,000 in
later runs, for Muse too. Doubling it hardly raised their scores.

An AI agent (Claude), not a person, wrote the tasks, ran the tests and reviewed the
code.

## Results

Every number in this table is from llama.cpp, on a laptop with an RTX 5080 (16 GB):

| | Muse | Muse, 4-bit | Inkling | Qwen4 | Qwen4, larger file |
| --- | --- | --- | --- | --- | --- |
| Runs at `high` effort or more | 3 | 1 | 3 | 3 | 3 |
| Weights in the file, in billions | 28 | 28 | 26 | 36 | 36 |
| Weights used for each token, in billions | 28 | 28 | 3 | 4 | 4 |
| **Tasks right in every run, of 7** | **6** | 6 | 2 | 2 | 2 |
| Attempts right | 19 of 21 | 6 of 7 | 13 of 21 | 11 of 21 | 10 of 21 |
| Attempts right with `low` effort | 17 of 28 | 4 of 7 | 9 of 14 | 10 of 21 | not run |
| Thousand tokens for a run | 78–110 | 75 | 93–127 | 100–116 | 143–164 |
| Tokens written a second | 71 | about 29 | 140 | 150 | about 50 |
| Code review, of 5 | 4.05 | not done | 3.75 | 3.45 | not done |

- **The better model** did 4 tasks every time that Inkling did not, and lost none.
  Luck alone gives a split at least this uneven in 1 of 8 tests. Against Qwen4 the
  split is the same.
- **More effort** helped Muse most: 19 of 21 attempts right instead of 17 of 28, for
  about seven times the tokens.
- **A larger file** brought no gain. Qwen4 in 4.5-bit is about as often right as in
  3-bit, and Muse in 4-bit had 6 of 7 tasks right in its only run.
- **No model is proven dependable.** One task, `sql_split`, was right only once in all
  runs. It is stricter than its text says.

### Other engines

| Model | Engine | Tasks right, of 7, in each run | Tokens written a second | Tokens read a second |
| --- | --- | --- | --- | --- |
| **Muse** | **llama.cpp** | **6, 7, 6** | **71** | 1,300 |
| | Magnitude | not tested | 80 | 950–1,020 |
| | Strata | not tested | 74 | 1,500–1,700 |
| | Seppia, without the helper | not tested | 33 | 1,610 |
| Inkling | llama.cpp | 5, 4, 4 | 140 | 1,980 |
| | Magnitude, Strata, Seppia | not tested | not tested | not tested |
| Qwen4 | llama.cpp | 3, 3, 5 | 150 | 2,250 |
| | Magnitude, without a helper | 3 | 135 | 630 |
| | Strata | 3 | 231 | 1,700 |
| | Seppia | 4 | 207 | 6,800 |

- **For Qwen4** the engine changes the speed a lot. The code was about equally good on all
  four, but the other three had only one run each.
- **For Muse** the first three engines are too close to call: its speed on llama.cpp alone
  goes from 55 to 90 tokens a second, depending on the text. Its helper does not fit on
  Seppia, so we do not plan to score it there.
- **The gaps** are tests that we did not run, not failures. Most are on the
  [roadmap](#roadmap). The larger file of Qwen4 and
  Muse in 4-bit were also tried on llama.cpp only.

[All measurements](results/README.md) are in the repository, one line for each run.

## Repository layout

| Folder | Purpose |
| --- | --- |
| [`local_llm/`](local_llm) | Loads the model and opens Vibe or Claude Code with it |
| [`bench/`](bench) | The test: coding tasks, speed, sandbox |
| [`tasks/`](tasks) | The seven tasks, each with hidden tests and a reference solution |
| [`results/`](results) | One line for each run |
| [`tests/`](tests) | Tests of the test itself, without a model |

## Commands

You need Linux, an NVIDIA card with 16 GB, Python 3.12 or newer and, for the tests,
`bubblewrap`. There are no Python packages to install. Build llama.cpp and get the model
first. Tried on Ubuntu 24.04 with CUDA 13.1; CUDA 13.2 [breaks this model](https://github.com/ggml-org/llama.cpp/issues/33751).

```bash
git clone https://github.com/ggml-org/llama.cpp ~/.local/share/llama.cpp
cd ~/.local/share/llama.cpp
git checkout 3c13a6e
cmake -B build131 -DCMAKE_BUILD_TYPE=Release -DGGML_CUDA=ON -DLLAMA_BUILD_UI=OFF -DLLAMA_BUILD_MTMD=OFF \
  -DCMAKE_CUDA_COMPILER=/usr/local/cuda-13.1/bin/nvcc -DCUDAToolkit_ROOT=/usr/local/cuda-13.1
cmake --build build131 --target llama-server -j 8
uvx --from huggingface_hub hf download ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF \
  Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_S.gguf dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf
```

Then link the command from the folder of this repository:
`ln -s "$PWD/local-llm" ~/.local/bin/local-llm`

| Command | Purpose | Time |
| --- | --- | --- |
| `local-llm vibe` or `local-llm claude` | Opens Mistral Vibe or Claude Code with the model | about 20 seconds to load |
| `local-llm start high` | Loads it for hard problems | the same |
| `local-llm stop` | Frees the graphics card | a moment |
| `python3 -m unittest` | Checks the test itself, without a model | about a second |
| `python3 -m bench coding muse --effort high` | Runs the seven tasks | about 12 minutes |
| `python3 -m bench speed muse` | Measures the speed | a few minutes |

Other programs can use the model at `http://127.0.0.1:8090/v1` under the name `muse`, only
from this computer. Vibe and Claude Code keep separate settings for it in
`~/.config/local-llm`, so your normal ones stay as they are.

To test another model, add its files and settings to
[`models.toml`](local_llm/models.toml). For another engine, start its server and add
`--engine strata --url http://127.0.0.1:8095/v1`, for example. Each run adds a line to
`results/` and saves what the model wrote in `runs/`. While a test runs, it holds
`/tmp/gpu0.lock`, so that other jobs can take turns with `flock`.

Do not edit a `prompt.md` or anything in `tasks/repo_fix/repo`: new results would no longer
compare with the old ones.

## Limits

- Seven tasks are few, and all are Python. Other tasks can give other numbers.
- The runs of one model differ in the seed, the effort or the limit of tokens.
- Muse and Inkling wrote code on llama.cpp only. That another engine gives the same code is
  likely, but not tested.
- Qwen4 in 3-bit had seven runs at `high` effort or more. The picture and the first table
  show the three that match those of Muse in engine, effort, seed and limit of tokens. The
  others are one run on each other engine and a fourth on llama.cpp, with 2 tasks right.
  All seven together had 23 of 49 attempts right, a little less than these three.
- The tasks are new, but of a common kind. That a model knew similar ones is likely.
- The code review covers four tasks for each of three models.
- Vibe and Claude Code were tried on one small project only, not in long sessions.
- The speeds of Muse in 4-bit and of Qwen4's larger file come from the coding runs, not
  from the speed test.

## Roadmap

- [ ] Score Muse on Magnitude and Strata, with three runs each
- [ ] Score Inkling on Magnitude and Seppia, with three runs each, and measure its speed there
- [ ] Find out whether Strata can run the same file of Inkling, and test it if so
- [ ] Repeat Qwen4 on Magnitude, Strata and Seppia, so that each has three runs
- [ ] Repeat Muse in 4-bit, which has only one run
- [ ] Add a version of `sql_split` whose text says everything that its tests check
- [ ] Add more tasks, also in languages other than Python
- [ ] Try Vibe and Claude Code in long sessions

## Related projects

- [llama.cpp](https://github.com/ggml-org/llama.cpp) runs the model.
- [Seppia](https://github.com/sfumato-ai/seppia) reads prompts fastest, but Muse and
  its helper do not fit on it.
- [The models of ISTA-DASLab](https://huggingface.co/ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF)
  are the compressed files tested here. Muse in 4-bit is by
  [Unsloth](https://huggingface.co/unsloth/Muse-Glimmer-1.5-30B-GGUF).
- [bubblewrap](https://github.com/containers/bubblewrap) keeps the code of the models
  away from the computer.

## Licensing

The code is under the [MIT License](LICENSE). The models and engines are not part of this
repository; each has its own license.
