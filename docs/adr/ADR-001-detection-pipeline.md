# ADR-001. Detection pipeline: rules + gazetteer + compact multilingual NER (int8)

**Status:** Accepted, 21 Dec 2026 (after the PoC). **Owner:** Dossan Amina.
**Linked requirements:** FR-1.1, FR-1.2, FR-1.3, FR-2.1, FR-2.2, NFR-1, SEC-1, SEC-4. **Risks:** R1, R3, R4.

## Context
Names, places and organizations in Kazakh and Russian change form with case endings
(«Айгерімге», «Данияру Касымову»). The gateway must find them locally (SEC-1) on an ordinary
CPU within 1 s for 2,000 characters (NFR-1). Identifiers (IIN, cards, IBAN) have check digits
and do not need a model.

## Alternatives
1. **KazNERD XLM-R large** (Kazakh-specific NER, 560M parameters), full or int8.
2. **WikiNEuRal mBERT** (multilingual NER, 178M), int8, plus a Kazakh first-name gazetteer.
3. **XLM-R base fine-tuned on WikiANN**, no quantization.
4. **Fine-tune XLM-R base on KazNERD + Russian data** ourselves (needs a GPU and ~30 h).
5. **A local LLM** prompted to list personal data (e.g. 7–8B model on CPU).

## Criteria (fixed before the PoC)
P1 strict recall of person names ≥ 0.85 per language; P2 precision ≥ 0.80; P3 p95 ≤ 1,000 ms for 2,000 chars
on 2 CPU threads; also licence, effort and how easy it is to replace.

## Evidence (poc/ner_cpu/results)
| Option | PER recall kk / ru / mixed | Precision | p95, ms | Result |
|---|---|---|---|---|
| 1 KazNERD large | 0.98 / 0.92 / 1.00 | 0.98 | 3,614 (int8: 1,424) | fails P3; ORG strict recall 0.00 |
| 2 WikiNEuRal int8 | 0.89 / 1.00 / 0.92 | 0.96 | 450 (cloud), 665 (team laptop) | **passes** |
| 3 XLM-R base WikiANN | 0.88 / 0.92 / 0.83 | 0.90 | 1,153 | fails P1, P3 |
| 4 Fine-tune | not tested | – | – | 30 h + GPU |
| 5 Local LLM | not tested | – | expected > 5 s on CPU | rejected on P3 |

## Decision
Option 2. Rules with validators find identifiers; the gazetteer and NER find names, places and
organizations. Overlaps are resolved in one place (Detector): rule matches win; same-type
gazetteer and NER spans are merged; an NER span with score ≥ 0.9 wins over a gazetteer match of a
different type («Алматы» is a place, not the name «Алмат»).

## Trade-offs
+ Only configuration that met all three criteria; 585 MB memory; no GPU.
− Licence CC BY-NC-SA 4.0: non-commercial use only (SEC-4, R3).
− Measured on synthetic data; real prompts may be harder (R1).
− The gazetteer must be maintained; names not in it rely on NER.

## Consequences
* NER sits behind an adapter (`ner.py`) with a pinned revision, so option 4 can replace the model
  without changing the Detector or the API.
* Contingency for R1/R3: option 4 in Colab (≈ 30 h, ≈ 4,565 KZT), see the plan.
* The evaluation corpus v2 must not share names with the gazetteer (leakage, R8).
