# PoC results

Environment: Windows-11-10.0.26300-SP0, Intel64 Family 6 Model 154 Stepping 3, GenuineIntel, 16 logical CPUs, 2 threads, Python 3.12.10, torch 2.16.0+cpu, transformers 5.27.1.

## Criteria

| Model | P1 PER strict recall kk / ru / mixed | P2 precision | P3 p95, 2,000 chars | Result |
| --- | --- | --- | --- | --- |
| wikineural_mbert_int8 | 0.88 / 1.00 / 0.92 ✓ | 0.96 ✓ | 665 ms ✓ | pass |

## Recall and precision by language and type

Strict recall (lenient recall in brackets) / precision.

| Model | Language | PER | LOC | ORG | All |
| --- | --- | --- | --- | --- | --- |
| wikineural_mbert_int8 | kk | 0.88 (0.89) / 0.95 | 1.00 (1.00) / 0.94 | 1.00 (1.00) / 1.00 | 0.91 (0.92) / 0.95 |
| wikineural_mbert_int8 | ru | 1.00 (1.00) / 1.00 | 0.93 (0.93) / 1.00 | 0.73 (0.80) / 0.75 | 0.95 (0.96) / 0.96 |
| wikineural_mbert_int8 | mixed | 0.92 (0.92) / 0.98 | 0.96 (0.96) / 1.00 | 0.90 (1.00) / 0.91 | 0.93 (0.94) / 0.98 |
| wikineural_mbert_int8 | ALL | 0.93 (0.94) / 0.98 | 0.96 (0.96) / 0.98 | 0.86 (0.91) / 0.86 | 0.93 (0.94) / 0.96 |

## Cost

| Model | Parameters | Load, s | Memory, MB | p50 short prompt, ms | p50 / p95, 2,000 chars, ms |
| --- | --- | --- | --- | --- | --- |
| wikineural_mbert_int8 | 92M | 2.2 | 585 | 21.8 | 644 / 665 |
