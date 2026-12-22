# Streaming Render Benchmark

**Temporal Render Lab** · Independent, one-person research project · [Lab homepage](https://temporal-render-lab.github.io/)

A lightweight, reproducible evaluator for time-bounded streaming rendering traces. The first release checks whether a required control event results in a correct, sufficiently clear frame actually presented to the client.

## Status

| Component | Status |
| --- | --- |
| Independently authored CPU trace evaluator | Implemented |
| Synthetic acceptance tests | Passed |
| SolarRenderer baseline integration | Planned |
| Real neural-rendering/GPU evaluation | Not performed |

This repository is not SolarRenderer, a model release, or a claim of improved video generation. All bundled traces and results are synthetic.

## Reproduce

Python 3.10+; no dependencies, API, model checkpoints, or GPU.

```sh
python -m unittest -v
python score.py --demo
python score.py --input synthetic_trace.json
```

The synthetic trace deliberately includes stale/wrong, blurred, delayed, and unpresented output cases. The outputs include required event count, deadline hit rate, missed IDs and latency conditional on successful events. The example is a scorer check, not a performance result.

## Input and interpretation

An experiment contains an explicit `kind` and a list of cases. Every matched trial includes four cells: clean or disturbed history, unchanged or changed state. A separate predeclared command ledger records each required event's ID, arrival time and deadline. The frame trace records command attribution and actual presentation time, with independently assessed geometry, appearance and sharpness booleans.

The scorer does not infer visual quality or whether a frame responds to a command. An instrumented renderer and independent scoring protocol must supply those labels. Missing, late, or unclear responses are not counted as successes. Conditional latency alone is insufficient.

## Public upstream and planned integration

- [SolarRenderer](https://github.com/Enderfga/SolarRenderer), an independent upstream project by SolarX and its authors.
- [Official inference guide](https://github.com/Enderfga/SolarRenderer/blob/main/docs/inference.md).
- [Official benchmark documentation](https://github.com/Enderfga/SolarRenderer/blob/main/eval/README.md).

The planned baseline is the released four-step block-causal path. Its reference CLI reads recorded structure and decodes a completed clip, so a live client measurement requires separate instrumentation. We do not claim upstream code, benchmark cases, weights or results as our own.

Only independent evaluator code and synthetic test data are included here. No upstream source files or model assets are redistributed. Review the [MiniMax H3 model license](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE) before using its model, derivatives or outputs; territorial and use restrictions apply.

## Next milestone

Integrate an authorized GPU execution with a fixed predeclared test protocol and independent quality checks, and assess behaviour across matched cases. No actual GPU result is reported.
