# Initial implementation status (21 December 2026)

## Thin end-to-end workflow

`/anonymize` → (AI service) → `/restore`, implemented in `src/gateway/` as one FastAPI service.

| Step | Module | Status |
| --- | --- | --- |
| Rule recognizers with validation: IIN, BIN (check digit, birth date), card (Luhn), KZ IBAN (mod 97), phone (+7/8), e-mail | `recognizers.py` | Done |
| Kazakh first-name gazetteer with Kazakh and Russian case endings, surname after a known first name | `gazetteer.py` | Done, ~55 names |
| NER: WikiNEuRal mBERT, int8 (choice from the PoC) | `ner.py` | Done |
| Merging of overlapping detections; organizations widened to the quotes | `pseudonymizer.py` | Done |
| Typed placeholders, one placeholder per value (incl. case forms of a known first name) | `pseudonymizer.py` | Done |
| Restoration, report of unknown placeholders | `pseudonymizer.py` | Done |
| Mapping store with 15-min expiry, in process memory | `store.py` | Done (Redis + AES-GCM planned) |
| Fail-closed: 503 if detection fails | `api.py` | Done |
| No text or values in logs | `api.py` | Done, tested |

## Evidence

- `py -m pytest`: 38 tests pass (recognizers, pseudonymization, expiry, API, logging).
- `py -m pytest -m slow`: 1 test with the real model passes.
- `scripts/demo_e2e.py` against the running service (cloud container, 2 CPUs):

```
Input:    Айгерім Серіковаға хат жаз: Нурлан Ахметов из ТОО «Дала Логистик» в Алматы просит перенести встречу. ИИН 900115300122, тел. +7 701 234 56 78. Дәуреннің өтінішін де қос.
Masked:   <PERSON_1> хат жаз: <PERSON_2> из ТОО «<ORGANIZATION_1>» в <LOCATION_1> просит перенести встречу. ИИН <IIN_1>, тел. <PHONE_1>. <PERSON_3> өтінішін де қос.
AI reply: Құрметті <PERSON_1>! <PERSON_2> (ТОО «<ORGANIZATION_1>», <LOCATION_1>) кездесуді ауыстыруды сұрады.
Restored: Құрметті Айгерім Серіковаға! Нурлан Ахметов (ТОО «Дала Логистик», Алматы) кездесуді ауыстыруды сұрады.
Warm /anonymize, 20 calls, 168 chars: median 59 ms, max 75 ms
```

The server log contained none of the original values. On the team’s Windows laptop (Intel 12th gen) the same demo gave median 56 ms, max 83 ms.

## Problems found while building it (fixed)

1. The gazetteer found only «Айгерім» in «Айгерім Серіковаға» and blocked the NER span, so the surname stayed visible. Fix: overlapping spans of the same type are merged; a surname after a known first name is included.
2. NER found only «Логистик» in «Дала Логистик». Fix: an organization inside quotes is masked up to the quotes.
3. «Алматы» matched the name «Алмат» + ending. Fix: a confident NER span of another type that covers the match wins.

## Known limitations (open)

- **Wrong case after restoration:** «Құрметті Айгерім Серіковаға!» keeps the dative form of the original. Grammatical restoration is planned (backlog item B-15).
- Full names in different cases (e.g. «Айгерім Серікова» and «Айгерім Серіковаға») get different placeholders.
- Organizations without quotes may be masked only in part.
- The mapping store is in memory: one process only, lost on restart.
- The text input is only text; attached files are out of scope for this course.

## Remaining work for the Midterm (working core scenario)

1. Browser extension for ChatGPT: intercept the prompt, call `/anonymize`, show detected values for review, send the masked text, call `/restore` on the answer.
2. Dockerfile and `docker compose up` for the service.
3. Evaluation script on the PoC test set for the whole pipeline (rules + gazetteer + NER), with names not in the gazetteer.
4. CI (GitHub Actions) running `py -m pytest` on each pull request.
