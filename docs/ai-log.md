# AI use log

Tool: Claude (Anthropic), claude.ai. Prompts are shortened and translated from Russian where needed.

## Assignment 2: PoC (21 December 2026)

## Disclosure

Tool: Claude (Anthropic), accessed through claude.ai.

The tool was used as an assistant for drafting code, documentation and analysis. All requests were formulated by the team. They are summarised below and, where originally written in Russian, translated into English.

Every AI-generated output was reviewed and tested by the team and corrected where necessary. The team takes full responsibility for the submitted work.

## Record of use

| No. | Date | Purpose of the request | Contribution of the AI tool | Affected artefacts |
| --- | --- | --- | --- | --- |
| 1 | 21 Dec 2026 | Design and implement a proof of concept (PoC) for named-entity recognition in Kazakh and Russian on a CPU, in a separate course repository, based on the Assignment 2 brief | Proposed the research question, acceptance criteria and decision rule; produced the synthetic test-set generator, metric computation, run script and unit tests; carried out the first comparison of three models | `poc/ner_cpu/`, `tests/` |
| 2 | 21 Dec 2026 | Follow-up experiment required by decision rule 4 of the PoC protocol | Ran int8-quantised variants of two models | `run_poc.py --quantize`, `results/` |
| 3 | 21 Dec 2026 | Implement a thin end-to-end version of the gateway | Implemented the recognisers, gazetteer, mapping store and API, with 38 automated tests and a demonstration script; the tests revealed three data leaks, which were then corrected | `src/gateway/`, `tests/`, `scripts/`, `docs/implementation-status.md` |
| 4 | 21 Dec 2026 | Prepare the Week 3 deliverables | Drafted the updated SRS, the estimated backlog, acceptance tests, the risk register with expected delay and financial exposure (prices and exchange rate taken from web sources) and the evaluation protocol | Week 3 report, `docs/backlog.csv` |
| 5 | 25 Dec 2026 | Prepare the Week 4 deliverables: C4 views, at least two ADRs, a mapping to ISO/IEC/IEEE 29148 and 42010 and to Kazakhstan legislation, the project plan and the Week 5 sprint | Drafted the architecture views, three ADRs, the standards mapping and the project plan; assigned weeks and owners in the backlog | `docs/architecture/`, `docs/adr/`, `docs/backlog.csv`, Week 4 report |

## Verification by the team

| Check | Status |
| --- | --- |
| Every file has been read and can be explained by its owner | Pending |
| Kazakh case forms in `data/generate.py` and suffixes in `src/gateway/gazetteer.py` checked by a native speaker | Pending |
| Tests and PoC re-run on the team's own computer and results compared | Completed on 25 Dec 2026: all tests passed, p95 = 665 ms |
| Architecture views agree with the code in `src/gateway/` | Pending |
| ADR-003 discussed with the supervisor | Pending |
| Weekly hours in the plan judged realistic by the team | Pending |
| National legal acts in the standards mapping confirmed with the supervisor | Pending |
