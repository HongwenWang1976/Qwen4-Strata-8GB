# Qwen4 35B on an 8 GB laptop GPU

**Strata on Windows · RTX 3070 Ti Laptop · 40 GB RAM · 256K context limit**

## Quick setup · Screenshot this block for your AI

```text
Adapt this Strata setup to my PC. Check hardware and version first.
Back up my current settings. Test a separate profile before replacing it.
Find compatible local files. Never guess paths or print credentials.

Reference: Windows | i9-12900H | RTX 3070 Ti Laptop 8 GB | RAM 40 GB
G-Helper Performance | Strata Control 0.1.94 + CUDA engine 0.1.94
Model: Qwen4-35B-A3B-Abliterated-UD-IQ4_XS
Engram: separate Q8_0 via --ple-gguf | --ple-io mmap
Draft: DFlash2 Q4_0 weights + Q4_0 selector + matching draft vocab
--draft dflash2 --draft-fallback none --draft-tap block-input
--spec 7 --draft-cap 7 --draft-conf 0.55
--max-context 262144 --kv q4_0 --kv-grow --kv-resident 32768
--prefill 3072 --expert-cache auto --pool-workers 5
--pool-affinity p-cores --prompt-cache 6 --prompt-cache-spread
--conversation-cache-mib 1024 --conversation-cache-min-free-mib 3072
--conversation-cache-min-tokens 1024 (observed at startup)
--vram-reserve-mib 512 (640 applied) | --vision on demand
Server: parallel 1 | API: reasoning_effort high | max_tokens 32768
Observed reasoning budget 24576 | sampling defaults | test seed 315

Environment variables (set each separately):
STRATA_CPU_EXPERTS=5   STRATA_RAM_KEEP_GIB=4   STRATA_L3_PF=0
STRATA_PREFILL_CPU_SHARE=0   STRATA_PREFILL_RING=128
STRATA_ROUTE_TAIL_SKIP=0     STRATA_PF_SMALL=1
STRATA_PREFILL_LAYER_MAJOR=0 STRATA_KV_AUTO_RESIDENT=1

Verify loaded files, cap 7, KV 32768 and free RAM in the startup log.
Check cold and reused prompts, speed, temperatures and code correctness.
```

This is a settings reference. The lines mix engine options, server settings, and observations. Use [profile.json](profile.json) for a machine-readable copy.

## What happened on a long task?

Can an 8 GB laptop GPU handle a coding task with nearly 100,000 input tokens and a second round of changes? On this machine, the daily configuration generated **34,520 tokens at 71.1 tokens/s** across two turns. The whole exchange took **9 minutes 14 seconds**, including prompt processing.

The first ten seconds of generation ran at **61.8 and 59.7 tokens/s**. Sustained throughput and startup speed tell different stories.

> The largest prompt in this comparison was 119,159 tokens. The 256K figure is the configured capacity. All runs used high reasoning effort and one request at a time.

[Daily settings](profile.json) · [Test method and prompts](METHODS.md) · [40 run records](runs.csv) · [Check the numbers](verify.py)

## What I kept

I kept Strata 0.1.94 with **UD-IQ4_XS, a separate Q8_0 Engram table, and DFlash2**. It passed every external check on this task. Both sets of tests written by the model itself failed, so I would still review its work before using it.

| Two-turn coding task | Daily IQ4_XS | Newer IQ4_XS | Newer UD-Q4_K_XL |
|---|---:|---:|---:|
| Control / CUDA engine | 0.1.94 / 0.1.94 | 0.1.98 / 0.1.97 | 0.1.98 / 0.1.97 |
| DFlash2 window cap / confidence | 7 / 0.55 | 7 / 0.48 | 7 / 0.48 |
| Turn 1 decode, tokens/s | 73.1 | 66.6 | 61.1 |
| Turn 2 decode, tokens/s | 68.3 | 67.2 | 58.5 |
| Combined decode, tokens/s | **71.1** | 66.9 | 59.8 |
| Tokens generated | 34,520 | 27,397 | 35,261 |
| Total elapsed time, seconds | 553.9 | **475.9** | 665.7 |
| External checks passed | **1,645 / 1,645** | 1,572 / 1,645 | 1,610 / 1,645 |
| Model-written test suites passed | 0 / 2 | 1 / 2 | 0 / 2 |

The newer IQ4_XS run finished first. It generated 7,123 fewer tokens and failed all 73 checks for the new reservation function. It returned conflict indices in the field meant for occupied time ranges. XL passed 38 more checks than the newer IQ4_XS run but left only 1,053 MiB of system memory free at its lowest point.

All six answers finished normally. Each configuration ran one two-turn task. The checks include repeated regression cases, so these counts should not be interpreted as general coding accuracy.

## Why the second turn started in 1.26 seconds

The daily configuration reused 118,917 of the second prompt's 119,159 tokens. It had to read only 242 new tokens.

| Daily run | Input tokens | Reused | Time to first token | First 10 s | Reasoning | Answer |
|---|---:|---:|---:|---:|---:|---:|
| Rank time slots | 98,289 | 0 | 67.23 s | 61.8 | 72.6 | 75.1 |
| Add reservations | 119,159 | 118,917 | 1.26 s | 59.7 | 64.4 | 73.2 |

The last three columns are in tokens/s. The first token can be a reasoning token. Time to visible answer text includes the reasoning phase as well.

## How this compares with other 8 GB setups

These three public Strata reports were selected for similar hardware or settings. They are individual reports, not a survey of usage. The tasks, sampling settings, and speed measurements differ.

| Setting | This laptop | [RTX 4070 Laptop, #8820](https://github.com/Niko1221/Strata/issues/8820) | [RTX 4060, #9949](https://github.com/Niko1221/Strata/issues/9949) | [RTX 4060 Laptop, #9374](https://github.com/Niko1221/Strata/issues/9374) |
|---|---|---|---|---|
| System RAM | 40 GB | 31.2 GiB visible | 48 GB | 32 GB |
| Main weights | Abliterated UD-IQ4_XS | UD-IQ4_XS | GSQ-RCO IQ3_XXS | GSQ-RCO IQ3_XXS |
| Engram | Separate Q8_0, mmap | Unspecified | Unspecified | Unspecified |
| Drafting | DFlash2, cap 7, confidence 0.55 | MTP, spec 3 | MTP, spec 12, MTP cap 3 | DFlash2, spec 6, confidence 0.70, lookup up to 16 |
| Context limit | 256K | 256K | 128K | 300K, optional 512K |
| KV format / GPU-resident tokens | Q4_0 / 32K | INT8 / 32K | INT8 / unspecified | FP16 / 4K |
| Prefill chunk | 3,072 | 4,096 | 4,096 cap | auto:2048 |
| GPU expert cache | Automatic, 1,030 slots in long run | Automatic | Automatic, 1,901 slots reported in one run | 6,000 configured, per layer |
| Workload | Two coding turns, 98K and 119K inputs | Fixed 32K prompt | About 11.8K input, temperature 0 | Fresh code / high-reuse HTML edit |
| Reported decode, tokens/s | 71.1 combined | 60.2 with Control 0.1.75.2 and engine 0.1.77 | 56.4 and 57.6 on 0.1.89 retest | 91.8 fresh / 200.3 editing |

The closest configuration is #8820. Both use the IQ4_XS family, a 256K limit, and 32K resident KV. This laptop uses lower-precision KV, DFlash2, and smaller prefill chunks. The 200.3 tokens/s editing result in #9374 depends on extensive reuse of existing code. For a new feature, its fresh-generation result is the more relevant comparison.

## Daily configuration

| Component | Setting |
|---|---|
| Hardware | Core i9-12900H, RTX 3070 Ti Laptop 8 GB, 39.7 GiB visible system RAM |
| Power profile | G-Helper Performance throughout |
| Model | Qwen4-35B-A3B-Abliterated-UD-IQ4_XS |
| Engram | Separate Q8_0 file, memory mapped |
| Drafter | DFlash2 with Q4_0 weights and Q4_0 selector, MTP disabled |
| Request | High reasoning effort, 32,768 output cap, 24,576 reasoning budget |
| KV cache | Q4_0, 262,144 total, 32,768 GPU-resident, remaining KV streamed |
| Experts | Automatic GPU cache, CPU worker setting 5, P-core affinity, calibrated PCIe split |
| VRAM reserve | 512 MiB configured, 640 MiB applied at launch |
| Vision | On demand, no images in this benchmark |

Q8_0 refers only to the Engram table. Every local variant used it, so this comparison cannot isolate the effect of changing Engram precision.

## Memory and heat

| Configuration | GPU expert slots | Minimum free RAM | Mean GPU power | Peak GPU temperature | Thermal slowdown samples |
|---|---:|---:|---:|---:|---:|
| Daily IQ4_XS | 1,030 | 5,114 MiB | 82.6 W | 85 °C | 0 / 344 |
| Newer IQ4_XS | 1,373 | 4,255 MiB | 78.2 W | 87 °C | 212 / 295 |
| Newer UD-Q4_K_XL | 949 | 1,053 MiB | 80.2 W | 85 °C | 0 / 412 |

The newer IQ4_XS run had the most expert slots and the most thermal slowdown samples. Temperature, generated content, and drafting settings varied along with the engine. The results do not establish an engine regression.

## Try a comparison on your machine

1. Prepare the model using the [Strata model guide](https://github.com/Niko1221/Strata/blob/v0.2.46/docs/QWEN4_35B.md). Keep a copy of your working settings. [profile.json](profile.json) is a reference, not an importable server configuration.
2. Check the startup log for the active drafter, actual window cap, resident KV, and expert slots. In one run, the launcher passed `--spec 7` but omitted `--draft-cap 7`. The engine reported a maximum of eight.
3. Use the [three startup prompts and two-turn task](METHODS.md). Record the reused prefix, decode time, generated tokens, and independent test results.
4. Run `python verify.py` with Python 3.9 or later to check the published aggregates. This reads the CSV locally and does not start a model.

If you share a comparison, include hardware, power mode, Control and engine versions, quantization, input length, reuse, output length, and workload. Remove credentials, personal paths, and private content from logs before posting.
