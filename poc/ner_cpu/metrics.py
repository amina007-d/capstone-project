"""Entity-level metrics for the NER PoC.

A gold value counts as found (strict) only if every non-space character of it
is covered by predicted spans of the correct type. This is the criterion fixed
in Assignment 1 (B.3, C.3). A lenient view (any overlap with the correct type)
is reported for comparison only.
"""
from collections import defaultdict

TYPES = ("PER", "LOC", "ORG")

# Model labels -> project types. Other labels (dates, money, ...) are ignored.
LABEL_MAP = {
    "PER": "PER", "PERSON": "PER",
    "LOC": "LOC", "GPE": "LOC", "LOCATION": "LOC",
    "ORG": "ORG", "ORGANISATION": "ORG", "ORGANIZATION": "ORG",
}


def map_label(label):
    """'B-PERSON' or 'PERSON' -> 'PER'; unknown labels -> None."""
    if label[:2] in ("B-", "I-"):
        label = label[2:]
    return LABEL_MAP.get(label.upper())


def fully_covered(text, gold, preds):
    """True if every non-space character of gold is inside a prediction of the same type."""
    covered = set()
    for p in preds:
        if p["label"] == gold["label"]:
            covered.update(range(max(p["start"], gold["start"]), min(p["end"], gold["end"])))
    return all(i in covered or text[i].isspace() for i in range(gold["start"], gold["end"]))


def overlaps(a, b):
    return a["start"] < b["end"] and b["start"] < a["end"]


def score(prompts, predictions):
    """prompts: list of {id, lang, text, entities}; predictions: {id: [spans]}.

    Returns counts per (lang, type) and overall, plus the list of errors.
    """
    c = defaultdict(lambda: {"gold": 0, "strict": 0, "lenient": 0, "pred": 0, "pred_ok": 0})
    errors = []
    for p in prompts:
        preds = predictions.get(p["id"], [])
        for g in p["entities"]:
            strict = fully_covered(p["text"], g, preds)
            lenient = any(overlaps(g, q) and q["label"] == g["label"] for q in preds)
            for key in ((p["lang"], g["label"]), (p["lang"], "ALL"), ("ALL", g["label"]), ("ALL", "ALL")):
                c[key]["gold"] += 1
                c[key]["strict"] += strict
                c[key]["lenient"] += lenient
            if not strict:
                errors.append({"id": p["id"], "kind": "missed" if not lenient else "partial",
                               "gold": g, "preds": [q for q in preds if overlaps(g, q)]})
        for q in preds:
            ok = any(overlaps(q, g) and q["label"] == g["label"] for g in p["entities"])
            for key in ((p["lang"], q["label"]), (p["lang"], "ALL"), ("ALL", q["label"]), ("ALL", "ALL")):
                c[key]["pred"] += 1
                c[key]["pred_ok"] += ok
            if not ok:
                errors.append({"id": p["id"], "kind": "false_positive", "pred": q})
    table = {}
    for (lang, label), v in c.items():
        table[f"{lang}/{label}"] = {
            **v,
            "recall_strict": v["strict"] / v["gold"] if v["gold"] else None,
            "recall_lenient": v["lenient"] / v["gold"] if v["gold"] else None,
            "precision": v["pred_ok"] / v["pred"] if v["pred"] else None,
        }
    return table, errors


def percentile(values, q):
    """Nearest-rank percentile, q in [0, 100]."""
    s = sorted(values)
    k = max(0, min(len(s) - 1, -(-q * len(s) // 100) - 1))
    return s[int(k)]
