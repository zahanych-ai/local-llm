# Results

Measured on a laptop with an RTX 5080 (16 GB, 130 W), 30 GB of RAM and Ubuntu 24.04. Every run is in [coding.jsonl](coding.jsonl) and [speed.jsonl](speed.jsonl).

**Muse in 3-bit won.** It scored highest, never ran out of tokens, and its code was the best in a blind review. Qwen4 writes up to three times as fast but fails more than half of the tasks.

## Coding: tasks passed, out of 7

One number per run.

| Model | Low effort | High effort | Highest effort or 48,000 tokens |
|---|---|---|---|
| **Muse Glimmer 1.5 30B, 3-bit** | 4, 4, 5, 4 | **6, 7** | **6** |
| Muse Glimmer 1.5 30B, 4-bit | 4 | 6 | |
| Inkling 2 Mini 26B-A3B, 3-bit | 5, 4 | 5, 4 | 4 |
| Qwen4 35B-A3B, 3-bit | 4, 3, 3, 2, 5 | 3, 3, 3, 3 | 5, 2, 4 |
| Qwen4 35B-A3B, 4.5-bit | | | 2, 4, 4 |

- The limit was 24,000 output tokens per request, and 48,000 in the last column. That column used `xhigh` effort, except for Inkling, which used `high`.
- Every score is from llama.cpp, except in the row of the 3-bit Qwen4. That one covers four engines, which made no clear difference. It leaves out two runs with three requests at once (1 and 2 passed).
- The smaller limit cut Qwen4 off in 8 of 11 runs and Inkling in 3 of 4, but doubling it hardly raised their scores.
- Seven tasks is a small set. Trust the order more than the exact numbers.
- `sql_split` is stricter than its prompt: it expects `a$b$c` to be one identifier, as in PostgreSQL. This is the same for every model.

## Speed at 64K of context, in tokens per second

The middle of all runs, with the slowest and fastest in brackets.

| Model | Engine | Writing | Reading |
|---|---|---|---|
| **Muse, 3-bit** | **llama.cpp** | **71 (55–90)** | 1,300 |
| | Magnitude | 80 (73–90) | 950–1,020 |
| | Strata | 74 (66–88) | 1,500–1,700 |
| | Seppia, without the drafter | 33 (32–33) | 1,610 |
| Inkling, 3-bit | llama.cpp | 140 (139–140) | 1,980 |
| Qwen4, 3-bit | Strata | 231 (220–242) | 1,700 |
| | Seppia | 207 (203–218) | 6,800 |
| | llama.cpp | 150 (148–152) | 2,250 |
| | Magnitude, without a drafter | 135 (135–136) | 630 |

- Muse's writing speed changes a lot from one text to the next, because its drafter guesses some text better than other text. The differences between llama.cpp, Magnitude and Strata are smaller than that spread, so they don't show that one is faster. llama.cpp was chosen because it is the simplest to set up and run.
- At 128K, which is what `local-llm` uses, Muse writes at 67 (59–79) and takes about 14,600 MiB of GPU memory. It uses an 8-bit KV cache: a 16-bit one also fits, but leaves only 900 MiB free.
- Runs without an effort in `speed.jsonl` come from an earlier version of the test, with only 2 to 7 runs each. The test now makes 8.

## Code quality

Three models each solved the same four tasks correctly. Claude then reviewed the 12 solutions without knowing which model wrote them.

| Model | Overall, of 5 | Correct beyond the hidden tests, of 5 |
|---|---|---|
| **Muse** | **4.05** | **4.0** |
| Inkling | 3.75 | 3.5 |
| Qwen4 | 3.45 | 3.0 |

## Ruled out

- **vLLM:** in the formats it needs, these models don't fit in 16 GB. Decided by size, not tested.
- **Seppia for Muse:** the model and its drafter don't fit together, even with 16K of context.
- **Nanbeige 4.3 3B:** its context alone needs about 22 GB for 128K tokens at full precision.
- **Neutrino-2:** not tested, because Inkling, the larger model it is based on, already scored below Muse.
