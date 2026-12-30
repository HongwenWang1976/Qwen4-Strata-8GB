# Benchmark method

[Overview](README.md) · [Run data](runs.csv) · [Reference test generator](cases.py)

## Scope

There are 33 startup samples, one warm-up, and six complete answers. Each request used the local Strata streaming API with one concurrent request, no images, and no desktop agent tools. Requests specified `seed=315`, `reasoning_effort=high`, and `max_tokens=32768`. Other sampling options followed the server defaults. The same seed did not guarantee identical completions.

- **Time to first token** starts when the request is sent and ends on the first reasoning or answer token. Visible answer text can arrive much later.
- **Startup rate** uses the difference between the first and last positive generation counters within ten seconds of the first token, divided by the actual interval. Shorter samples use the available interval. Server status was sampled about every 0.3 seconds.
- **Reasoning and answer rates** use counter differences within each phase. **Combined decode** divides total generated tokens by total engine decode time. For the daily configuration, `34520 × 1000 / (282123 + 203363) ≈ 71.1` tokens/s. Including prompt processing and request overhead gives about 62.3 tokens/s.
- **Draft acceptance** divides accepted by proposed draft tokens. Engine counters can include suffix drafts. Only short probes ending before answer text appeared contribute to the reasoning-only rate. Long requests provide an aggregate acceptance rate.
- **Hardware samples** cover prefill and generation. CPU load, free system RAM, and NVIDIA telemetry were sampled about every 1.6 seconds. Power and thermal flags can overlap. GPU temperature was 76 °C before loading each long-run configuration.

## Startup probes

Each row starts with a model reload, followed by three separate questions in the same order. The client stopped each stream after 16 seconds of generation or when answer text began. The warm-up run added a matrix-chain optimization prompt lasting about 6.6 seconds, excluded from the row's mean.

| CSV tag | Configuration | Startup rates, tokens/s | Mean | Reasoning-only acceptance | Pure samples |
|---|---|---|---:|---:|---:|
| old | Daily 7 / 0.55 | 50.5, 63.2, 53.7 | 55.8 | 70.6% | 3 |
| new | Newer stock launcher, cap 8 / 0.55 | 55.7, 60.6, 50.9 | 55.7 | 68.7% | 3 |
| ctrl | Newer 7 / 0.55 | 50.9, 63.5, 52.4 | 55.6 | 70.9% | 3 |
| tight | Newer 6 / 0.60 | 51.4, 62.0, 51.1 | 54.8 | 71.2% | 3 |
| wide | Newer 8 / 0.45 | 53.5, 61.8, 54.3 | 56.5 | 61.6% | 3 |
| warm | Newer 7 / 0.55 with warm-up | 53.5, 65.9, 49.9 | 56.4 | 69.2% | 3 |
| bf | Newer 7 / 0.55 with BF16 selector | 51.2, 76.5, 58.4 | 62.0 | 67.4% | 3 |
| mid | Newer 7 / 0.48 | 75.8, 82.6, 66.0 | 74.8 | 69.1% | 2 |
| midR | Repeat newer 7 / 0.48 | 66.4, 78.9, 62.6 | 69.3 | 64.9% | 3 |
| oldR | Repeat daily | 62.6, 80.4, 62.1 | 68.4 | 75.3% | 2 |
| ctrlR | Repeat newer 7 / 0.55 | 64.5, 82.2, 62.8 | 69.8 | 70.8% | 3 |

The first question in `mid` reached answer text in about 6.4 seconds. The first questions in `mid` and `oldR` are excluded from reasoning-only acceptance. Several configurations sped up on retest. Run order was not randomized.

### Questions in English

The benchmark used Chinese prompts. These English translations describe the tasks. Language changes can affect tokenization and acceptance rates.

1. Design a server event queue for a multiplayer game that supports reordering, undo, and reconnection. Handle equal timestamps, duplicate packets, and late collisions. Provide runnable TypeScript, eight counterexample tests, a proof of consistent replay, and time and space complexity.
2. Choose exactly 12 squares on an 8 by 8 board. No two may share an edge, and every row and column must contain at least one. Derive an exact counting method up to rotation and reflection. Implement it in Python, verify small cases by brute force, and prove the complexity.
3. Write a skeletal animation mixer for 3D models in plain JavaScript. Handle different skeleton proportions, root motion, shortest-path quaternion interpolation, foot sliding, and degenerate two-bone inverse kinematics. Provide runnable code, derivations, and automated edge-case tests.

## Two-turn coding workload

The daily copy was `longOld`. Both `longIQmid` and `longXLmid` used Control 0.1.98 with the Windows NVIDIA CUDA 0.1.97 engine from [Strata v0.2.46](https://github.com/Niko1221/Strata/releases/tag/v0.2.46). Except for `new`, the newer runs used an isolated launcher copy that restored the missing `--draft-cap` after argument processing. The startup log confirmed the effective cap. DFlash2 could end a window early using cumulative confidence. No phase switching or feedback controller changed the thresholds during an answer.

All three runs started with the same JavaScript reference, three retrieval markers, and a scheduler core using half-open intervals. Together the first prompt contained 98,289 tokens. The reference source, model responses, and private reasoning are not distributed. Use your own codebase to run a comparable workload. This package allows you to audit the aggregates and generate the test vectors. It does not reproduce the original token stream.

1. **Rank slots, turn 5.** Consider candidate slots of length width starting at `lo + k × step` for nonnegative integer k. Rank by total overlap across groups, counting overlaps within a group only once. Break ties by earlier start. Preserve the existing API and inputs. Include tests and the three markers.
2. **Reserve, turn 6.** Retain the previous answer and reasoning context. Accept valid non-overlapping requests in order, allowing touching endpoints. Return zero-based accepted and rejected indices and the merged final occupied ranges. Submit the full extension again.
3. **Evaluation.** Run 786 external checks on the first response and 859 on the second. Separately run each response's selfTest. Shared regression cases count in both rounds. The 1,645 checks represent one two-turn workload.

Run `python cases.py` to emit JSON test vectors. Each entry contains a function name, arguments, and expected result. The generator never runs model-generated code. The original evaluator also checked for input mutation. Run `python verify.py` to recompute the aggregates from the CSV. Both scripts use the standard library.

## Limits and CSV fields

- The daily and newer runs differed in both version and confidence. The XL test path lacked the SSD conversation spill tier. Its second request still reused 116,042 tokens.
- Responses varied in reasoning and code length. The test never filled the entire 256K context.
- In `runs.csv`, `ms` is engine decode time in milliseconds, `seconds` is request duration, and `pure` marks a reasoning-only probe. `capCount` and `swThermCount` count GPU power-cap and software thermal slowdown samples. Blank cells indicate missing or inapplicable data.
