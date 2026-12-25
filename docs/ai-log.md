# AI use log

Tool: Claude (Anthropic), claude.ai. Prompts are shortened and translated from Russian where needed.

## Assignment 2: PoC (21 December 2026)

| No. | Prompt | Result | Affected parts |
| --- | --- | --- | --- |
| 1 | Assignment 2 brief attached; choices: separate course repository, PoC on NER for Kazakh/Russian on a CPU, code first | Technical question, criteria and decision rule; test set generator; metrics; run script; tests; first run with 3 models | `poc/ner_cpu/`, `tests/` |
| 2 | (Follow-up by the assistant under decision rule 4) | Quantized runs of two models | `run_poc.py --quantize`, `results/` |
| 3 | "Как тебе удобно" (continue with Assignment 2) | Thin end-to-end service, recognizers, gazetteer, store, API, 38 tests, demo; three leaks found by the tests and fixed | `src/gateway/`, `tests/`, `scripts/`, `docs/implementation-status.md` |
| 4 | "да" (prepare the Week 3 documents) | SRS update, backlog with hours, acceptance tests, risk register with expected delay and financial exposure (prices and exchange rate looked up on the web), evaluation protocol | Week 3 report, `docs/backlog.csv` |

## Checks by the team

- [ ] Read every file and can explain it
- [ ] Checked the Kazakh case forms in `data/generate.py` and the suffixes in `src/gateway/gazetteer.py`
- [x] Ran the tests and the PoC on our own computer and compared the results (25 Dec 2026: pass, p95 665 ms)


## Prompt 5 (25 Dec 2026): Week 4 architecture and plan

"Do C4 views, at least two ADRs, ISO/IEC/IEEE 29148 and 42010 mapping with Kazakhstan norms, and the project plan with the Week 5 sprint; deadline end of next week."
Used for: docs/architecture, docs/adr, docs/backlog.csv (weeks, owners), the Week 4 report.
Team checks: [ ] views agree with the code in src/gateway; [ ] ADR-003 discussed with the supervisor; [ ] hours per week realistic for us; [ ] national acts confirmed with the supervisor.
