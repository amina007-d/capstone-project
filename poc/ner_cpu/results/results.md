# PoC results

Environment: Linux-6.18.44-fc-v3140-x86_64-with-glibc2.39, x86_64, 2 logical CPUs, 2 threads, Python 3.13.18, torch 2.16.0+cu132, transformers 5.27.1.

## Criteria

| Model | P1 PER strict recall kk / ru / mixed | P2 precision | P3 p95, 2,000 chars | Result |
| --- | --- | --- | --- | --- |
| kaznerd_large | 0.98 / 0.92 / 1.00 ✓ | 0.98 ✓ | 3614 ms ✗ | fail |
| kaznerd_large_int8 | 0.98 / 0.92 / 0.95 ✓ | 0.97 ✓ | 1424 ms ✗ | fail |
| wikineural_mbert | 0.89 / 1.00 / 0.92 ✓ | 0.97 ✓ | 1479 ms ✗ | fail |
| wikineural_mbert_int8 | 0.89 / 1.00 / 0.92 ✓ | 0.96 ✓ | 450 ms ✓ | pass |
| xlmr_base_wikiann | 0.88 / 0.92 / 0.83 ✗ | 0.90 ✓ | 1153 ms ✗ | fail |

## Recall and precision by language and type

Strict recall (lenient recall in brackets) / precision.

| Model | Language | PER | LOC | ORG | All |
| --- | --- | --- | --- | --- | --- |
| kaznerd_large | kk | 0.98 (0.98) / 1.00 | 1.00 (1.00) / 1.00 | 0.00 (0.50) / 1.00 | 0.88 (0.93) / 1.00 |
| kaznerd_large | ru | 0.92 (1.00) / 1.00 | 1.00 (1.00) / 0.75 | 0.00 (1.00) / 1.00 | 0.79 (1.00) / 0.95 |
| kaznerd_large | mixed | 1.00 (1.00) / 1.00 | 1.00 (1.00) / 1.00 | 0.00 (1.00) / 1.00 | 0.90 (1.00) / 1.00 |
| kaznerd_large | ALL | 0.97 (0.99) / 1.00 | 1.00 (1.00) / 0.92 | 0.00 (0.86) / 1.00 | 0.86 (0.98) / 0.98 |
| kaznerd_large_int8 | kk | 0.98 (0.98) / 1.00 | 1.00 (1.00) / 1.00 | 0.00 (0.50) / 1.00 | 0.88 (0.93) / 1.00 |
| kaznerd_large_int8 | ru | 0.92 (1.00) / 1.00 | 1.00 (1.00) / 0.75 | 0.00 (1.00) / 0.83 | 0.79 (1.00) / 0.93 |
| kaznerd_large_int8 | mixed | 0.95 (0.95) / 1.00 | 1.00 (1.00) / 1.00 | 0.00 (1.00) / 1.00 | 0.87 (0.97) / 1.00 |
| kaznerd_large_int8 | ALL | 0.95 (0.98) / 1.00 | 1.00 (1.00) / 0.92 | 0.00 (0.86) / 0.91 | 0.85 (0.97) / 0.97 |
| wikineural_mbert | kk | 0.89 (0.89) / 0.95 | 1.00 (1.00) / 1.00 | 1.00 (1.00) / 1.00 | 0.92 (0.92) / 0.97 |
| wikineural_mbert | ru | 1.00 (1.00) / 1.00 | 0.93 (0.93) / 0.82 | 0.87 (0.93) / 0.93 | 0.97 (0.98) / 0.96 |
| wikineural_mbert | mixed | 0.92 (0.92) / 1.00 | 1.00 (1.00) / 1.00 | 1.00 (1.00) / 1.00 | 0.95 (0.95) / 1.00 |
| wikineural_mbert | ALL | 0.94 (0.94) / 0.98 | 0.98 (0.98) / 0.95 | 0.94 (0.97) / 0.97 | 0.95 (0.95) / 0.97 |
| wikineural_mbert_int8 | kk | 0.89 (0.89) / 0.95 | 1.00 (1.00) / 0.94 | 1.00 (1.00) / 1.00 | 0.92 (0.92) / 0.95 |
| wikineural_mbert_int8 | ru | 1.00 (1.00) / 1.00 | 0.93 (0.93) / 1.00 | 0.73 (0.80) / 0.75 | 0.95 (0.96) / 0.96 |
| wikineural_mbert_int8 | mixed | 0.92 (0.92) / 0.98 | 0.96 (0.96) / 1.00 | 0.90 (1.00) / 0.91 | 0.93 (0.94) / 0.98 |
| wikineural_mbert_int8 | ALL | 0.94 (0.94) / 0.98 | 0.96 (0.96) / 0.98 | 0.86 (0.91) / 0.86 | 0.93 (0.94) / 0.96 |
| xlmr_base_wikiann | kk | 0.88 (0.89) / 1.00 | 1.00 (1.00) / 0.71 | 0.40 (0.40) / 0.80 | 0.84 (0.86) / 0.92 |
| xlmr_base_wikiann | ru | 0.92 (0.92) / 1.00 | 0.87 (0.87) / 1.00 | 0.00 (0.07) / 0.10 | 0.77 (0.78) / 0.90 |
| xlmr_base_wikiann | mixed | 0.83 (0.86) / 1.00 | 1.00 (1.00) / 0.81 | 0.00 (0.00) / 0.00 | 0.79 (0.81) / 0.90 |
| xlmr_base_wikiann | ALL | 0.88 (0.89) / 1.00 | 0.96 (0.96) / 0.82 | 0.11 (0.14) / 0.28 | 0.80 (0.81) / 0.90 |

## Cost

| Model | Parameters | Load, s | Memory, MB | p50 short prompt, ms | p50 / p95, 2,000 chars, ms |
| --- | --- | --- | --- | --- | --- |
| kaznerd_large | 559M | 17.02 | 2100 | 200.1 | 2884 / 3614 |
| kaznerd_large_int8 | 257M | 6.81 | 2930 | 65.6 | 1289 / 1424 |
| wikineural_mbert | 177M | 5.02 | 846 | 62.4 | 1019 / 1479 |
| wikineural_mbert_int8 | 92M | 1.71 | 891 | 25.1 | 381 / 450 |
| xlmr_base_wikiann | 277M | 8.53 | 1180 | 54.0 | 964 / 1153 |
