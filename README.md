# PII Anonymization Gateway: course project

Course work for the graduation project «Development of a System for Detecting and Anonymizing Personal Data Before Sending Text to Artificial Intelligence Services».

**Team:** Dossan Amina, Abzhamal Nazerke (SE-2422). **Supervisor:** Sakhipov A.A.

**Prior work** (before this course): https://github.com/amina007-d/pii-anonymization-gateway, tag `pre-defense-1`.

**Task board (course):** [ADD: link to the course YouTrack project]. **Repository:** https://github.com/amina007-d/capstone-project. Diploma board (prior work): https://pii-gateway.youtrack.cloud/projects/DIP

## Contents

| Folder | What |
| --- | --- |
| `poc/ner_cpu/` | Assignment 2 PoC: name detection in Kazakh, Russian and mixed prompts on a CPU |
| `src/gateway/` | Thin end-to-end implementation: `/anonymize` and `/restore` |
| `scripts/demo_e2e.py` | Demo of the core workflow against the running service |
| `tests/` | Automated tests (pytest) |
| `docs/architecture/` | C4 views, core-scenario sequence and deployment (sources + PNG/SVG; `python docs/architecture/build_views.py`) |
| `docs/adr/` | Architecture Decision Records ADR-001…003 |
| `docs/backlog.csv` | Product backlog with owners, hours and weeks |
| `docs/implementation-status.md` | What works, what is open, what remains for the Midterm |
| `docs/ai-log.md` | Key prompts used with AI tools |

## Quick start

```
py -m pip install -r requirements.txt
py -m pytest                    # fast tests, no model
py -m pytest -m slow            # test with the real NER model (downloads ~700 MB once)
py -m uvicorn src.gateway.api:app --port 8000
py scripts/demo_e2e.py          # in a second terminal
```

`PII_NER=off` runs the service with rules and the gazetteer only.

How to run the PoC: `poc/ner_cpu/README.md`.
