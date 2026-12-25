# PoC: name detection in Kazakh, Russian and mixed prompts on a CPU

Riskiest component: risk **R1** in the risk register (quality of the NER model, score 9). Written and committed **before** the models were run.

## Technical question

Can an existing XLM-RoBERTa-family NER model, without our own fine-tuning, find personal names, locations and organizations in Kazakh, Russian and mixed-language prompts accurately enough, and fast enough on a CPU without a GPU?

## Success criteria (fixed before testing)

| ID | Metric | Threshold | Source |
| --- | --- | --- | --- |
| P1 | Strict recall for **PER**, separately for Kazakh, Russian and mixed prompts | ≥ 0.85 in each language | FR-1.2 (Assignment 1, M2) |
| P2 | Precision for PER + LOC + ORG, all languages | ≥ 0.80 | FR-1.2 |
| P3 | 95th percentile latency for a 2,000-character text, 2 CPU threads, after warm-up | ≤ 1,000 ms | NFR-1 (Assignment 1, M7) |

**Strict recall:** a value counts as found only if every character of it is covered by predicted spans of the correct type. A partly hidden name is a miss. **Lenient recall** (any overlap) is reported only for comparison.

LOC and ORG recall are reported, but they are not pass/fail criteria for this PoC, because addresses will also be handled by rules.

## Decision rule (fixed before testing)

1. One model meets P1–P3 in all three languages → use it as the NER component.
2. No single model meets P1, but one model per language does, and P3 holds → route by language.
3. P1 fails → keep the planned fine-tuning of XLM-R base on KazNERD and Russian data, and use rules and the name gazetteer to cover the gap.
4. Only P3 fails → use a base-size model, quantization or ONNX export.

## Models (revisions pinned in `run_poc.py`)

| Key | Model | Size | Why |
| --- | --- | --- | --- |
| `kaznerd_large` | yeshpanovrustem/xlm-roberta-large-kaznerd (CC BY 4.0) | XLM-R large | Trained on KazNERD; best published Kazakh model |
| `wikineural_mbert` | Babelscape/wikineural-multilingual-ner (CC BY-NC-SA 4.0) | mBERT base | Multilingual, includes Russian |
| `xlmr_base_wikiann` | Davlan/xlm-roberta-base-wikiann-ner | XLM-R base | Same size as the planned model; shows the latency of a base model |

## Data

`data/generate.py` creates a fixed synthetic set (seed 42) with fictitious names, cities and organizations. No real personal data is used.

- **Accuracy set:** 198 short prompts (66 Kazakh, 66 Russian, 66 mixed), with names in different grammatical cases, e.g. «Айгерім Серіковаға», «Нурланом Ахметовым». Six prompts per language contain no entities and test false positives. In total there are 285 entities: 195 PER, 55 LOC, 35 ORG.
- **Latency set:** 60 texts of 2,000 characters (20 per language), made from the same prompts.

The models were not trained on these texts, so there is no evaluation leakage. The set is small and template-based, so it is optimistic compared with real prompts.

## How to run

```
py -m pip install -r requirements.txt
py poc/ner_cpu/data/generate.py
py -m pytest
py poc/ner_cpu/run_poc.py --model kaznerd_large
py poc/ner_cpu/run_poc.py --model wikineural_mbert
py poc/ner_cpu/run_poc.py --model xlmr_base_wikiann
py poc/ner_cpu/summarize.py
```

The first run downloads the models (about 2.2 GB for the large one). Results go to `results/`: one JSON file per model, all predictions, all errors and `results.md`.

## Results (first run, 21 December 2026)

Environment: cloud Linux container, 2 logical CPUs, 2 threads, Python 3.13, torch 2.16, transformers 5.27. Full tables: `results/results.md`; every prediction and error: `results/*_predictions.jsonl`, `results/*_errors.jsonl`.

| Model | P1: PER strict recall kk / ru / mixed (≥ 0.85) | P2: precision (≥ 0.80) | P3: p95, 2,000 chars (≤ 1,000 ms) | Result |
| --- | --- | --- | --- | --- |
| kaznerd_large | 0.98 / 0.92 / 1.00 | 0.98 | 3,614 ms | fail (P3) |
| wikineural_mbert | 0.89 / 1.00 / 0.92 | 0.97 | 1,479 ms | fail (P3) |
| xlmr_base_wikiann | 0.88 / 0.92 / **0.83** | 0.90 | 1,153 ms | fail (P1, P3) |
| kaznerd_large_int8 | 0.98 / 0.92 / 0.95 | 0.97 | 1,424 ms | fail (P3) |
| **wikineural_mbert_int8** | **0.89 / 1.00 / 0.92** | **0.96** | **450 ms** | **pass** |

The two `_int8` rows were added after the first three runs, following decision rule 4 (only P3 failed). The criteria were not changed. The `--quantize` flag applies dynamic int8 quantization to the linear layers.

## Reproduction on the team's laptop (25 December 2026)

Windows 11, Intel 12th generation (16 logical CPUs, run with 2 threads), Python 3.12, torch 2.16 (CPU build). Only the selected configuration was run; results in `results/laptop/`. A run on a Mac follows in `results/mac/`.

| Model | P1: PER strict recall kk / ru / mixed | P2: precision | P3: p95, 2,000 chars | Result |
| --- | --- | --- | --- | --- |
| wikineural_mbert_int8 | 0.88 / 1.00 / 0.92 | 0.96 | 665 ms | **pass** |

Accuracy matches the cloud run except for one Kazakh name that was covered only in part (strict 0.88, lenient 0.89); int8 arithmetic can differ slightly between CPUs. Latency is higher than on the cloud container (p50 644 ms against 381 ms), but still below 1 second.

## Findings

1. **Accuracy of existing models is enough for names; speed on a 2-core CPU is not.** Without quantization, no model met the 1-second limit for a 2,000-character text.
2. **Quantization solves the speed problem for the multilingual model.** WikiNEuRal (mBERT) with int8 quantization met all three criteria: p95 fell from 1,479 to 450 ms, and PER recall did not change.
3. **The remaining errors are inflected Kazakh first names written alone.** All 12 missed names of WikiNEuRal are forms like «Айгерімге», «Дәуреннің», «Бекзатқа». Full names with an inflected surname («Айгерім Серіковаға») were found.
4. **The Kazakh model is the most accurate on Kazakh but too slow.** KazNERD large found 0.98 of Kazakh names, but even quantized it needs 1.4 s at p95. It also marks organization names together with a closing quote («Сервис»»), so strict ORG recall is 0.00, and it labels the Russian word «В» as a location.
5. **A base XLM-R model without Kazakh or Russian training data is not enough**: 0.83 PER recall in mixed text and 0.11 ORG recall.

## Decision

- **MVP:** use WikiNEuRal mBERT with int8 quantization as the NER component.
- **Gap:** add a Kazakh first-name gazetteer with case suffixes (-ға/-ге/-қа/-ке, -ның/-нің/-дың/-дің/-тың/-тің, -ны/-ні/-ды/-ді/-ты/-ті) to cover finding 3. This was already planned.
- **Licence:** WikiNEuRal is CC BY-NC-SA 4.0 (non-commercial). This is acceptable for the graduation project but not for commercial use. The planned fine-tuning of XLM-R base on KazNERD and Russian data stays as the contingency.
- **Risk register:** R1 probability lowered; new risks: licence restriction and slower hardware at the customer.

## Limitations

- The test set is synthetic and built from 14 templates per language, so results on real prompts will be lower.
- The full comparison ran on a 2-core cloud container; only the selected model was repeated on one team laptop. Latency must be measured again on the organization's server.
- Each model was run once; latency was not repeated across runs.
- Only 12 Kazakh first names and 12 Kazakh full names are used; rare names and names of other origins are not covered.
- Addresses are not tested here; they will be handled by rules.
