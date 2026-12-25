# PoC results

Environment: macOS-26.2-arm64-arm-64bit, arm, 8 logical CPUs, 2 threads, Python 3.12.2, torch 2.16.0, transformers 5.27.1.

## Criteria

| Model | P1 PER strict recall kk / ru / mixed | P2 precision | P3 p95, 2,000 chars | Result |
| --- | --- | --- | --- | --- |
| wikineural_mbert_int8 | 0.85 / 1.00 / 0.92 ✗ | 0.97 ✓ | 1191 ms ✗ | fail |

## Recall and precision by language and type

Strict recall (lenient recall in brackets) / precision.

| Model | Language | PER | LOC | ORG | All |
| --- | --- | --- | --- | --- | --- |
| wikineural_mbert_int8 | kk | 0.85 (0.86) / 0.95 | 1.00 (1.00) / 0.94 | 1.00 (1.00) / 1.00 | 0.89 (0.90) / 0.95 |
| wikineural_mbert_int8 | ru | 1.00 (1.00) / 1.00 | 0.93 (0.93) / 1.00 | 0.87 (0.93) / 0.82 | 0.97 (0.98) / 0.97 |
| wikineural_mbert_int8 | mixed | 0.92 (0.92) / 1.00 | 0.96 (0.96) / 1.00 | 1.00 (1.00) / 0.83 | 0.94 (0.94) / 0.98 |
| wikineural_mbert_int8 | ALL | 0.92 (0.93) / 0.98 | 0.96 (0.96) / 0.98 | 0.94 (0.97) / 0.87 | 0.93 (0.94) / 0.97 |

## Cost

| Model | Parameters | Load, s | Memory, MB | p50 short prompt, ms | p50 / p95, 2,000 chars, ms |
| --- | --- | --- | --- | --- | --- |
| wikineural_mbert_int8 | 92M | 5.72 | -59 | 39.9 | 1177 / 1191 |
