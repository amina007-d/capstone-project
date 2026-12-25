"""End-to-end demo against a running service.

1. Start the service:  py -m uvicorn src.gateway.api:app --port 8000
2. In another terminal: py scripts/demo_e2e.py
All values in the demo are fictitious; the IIN is generated with a valid check digit.
"""
import statistics
import sys
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.gateway.recognizers import iin_check_digit  # noqa: E402

IIN = "90011530012" + str(iin_check_digit("90011530012"))
TEXT = (f"Айгерім Серіковаға хат жаз: Нурлан Ахметов из ТОО «Дала Логистик» в Алматы просит перенести встречу. "
        f"ИИН {IIN}, тел. +7 701 234 56 78. Дәуреннің өтінішін де қос.")
AI_REPLY = "Құрметті <PERSON_1>! <PERSON_2> (ТОО «<ORGANIZATION_1>», <LOCATION_1>) кездесуді ауыстыруды сұрады."


def main(base="http://127.0.0.1:8000"):
    c = httpx.Client(base_url=base, timeout=120)
    c.post("/anonymize", json={"text": TEXT})  # warm-up, loads the model
    times = []
    for _ in range(20):
        t = time.perf_counter()
        r = c.post("/anonymize", json={"text": TEXT}).json()
        times.append(time.perf_counter() - t)
    restored = c.post("/restore", json={"session_id": r["session_id"], "text": AI_REPLY}).json()
    print("Input:   ", TEXT)
    print("Masked:  ", r["text"])
    print("AI reply:", AI_REPLY)
    print("Restored:", restored["text"])
    print(f"Warm /anonymize, 20 calls, {len(TEXT)} chars: median {statistics.median(times) * 1000:.0f} ms, "
          f"max {max(times) * 1000:.0f} ms")


if __name__ == "__main__":
    main(*sys.argv[1:])
