"""Detection pipeline, pseudonymization and restoration."""
import re

from . import gazetteer, ner, recognizers

# Higher wins when spans overlap: validated identifiers first.
PRIORITY = {"rule": 3, "gazetteer+ner": 2, "gazetteer": 2, "ner": 1}
PLACEHOLDER_RE = re.compile(r"<([A-Z]+)_(\d+)>")


QUOTES = {"«": "»", '"': '"', "“": "”"}


def _expand_to_quotes(text, span):
    """An organization inside quotes is masked as a whole: «Дала Логистик», not «Дала <ORG>»."""
    left = max((text.rfind(q, 0, span["start"]), q) for q in QUOTES)
    if left[0] < 0:
        return span
    right = text.find(QUOTES[left[1]], left[0] + 1)
    if right >= span["end"] and "\n" not in text[left[0]:right] and right - left[0] <= 80:
        return {**span, "start": left[0] + 1, "end": right}
    return span


def _overlap(a, b):
    return a["start"] < b["end"] and b["start"] < a["end"]


def detect(text, use_ner=True):
    rules = recognizers.find_identifiers(text)
    soft = gazetteer.find_names(text) + (ner.find_entities(text) if use_ner else [])
    soft = [_expand_to_quotes(text, s) if s["type"] == "ORGANIZATION" else s for s in soft]
    # 1. Validated identifiers win any conflict.
    chosen = []
    for s in sorted(rules, key=lambda s: -(s["end"] - s["start"])):
        if not any(_overlap(s, c) for c in chosen):
            chosen.append(s)
    # 2. Overlapping names and entities of the same type are merged, so that no part
    #    of a value stays visible (e.g. a first name from the gazetteer and a full name from NER).
    merged = []
    for s in sorted(soft, key=lambda s: s["start"]):
        if any(_overlap(s, c) for c in chosen):
            continue
        last = merged[-1] if merged else None
        if last and last["type"] == s["type"] and _overlap(last, s):
            same = (last["start"], last["end"]) == (s["start"], s["end"])
            last.update(start=min(last["start"], s["start"]), end=max(last["end"], s["end"]),
                        score=max(last["score"], s["score"]),
                        source=last["source"] if last["source"] == s["source"] else "gazetteer+ner")
            if not same:
                last.pop("base", None)
        elif last and _overlap(last, s):
            # Different types: a confident NER span that covers the gazetteer match wins
            # («Алматы» is a city, not the name «Алмат» + ending); otherwise the gazetteer wins.
            a, b = (last, s) if last["source"] == "ner" else (s, last)
            ner_covers = a["source"] == "ner" and a["start"] <= b["start"] and a["end"] >= b["end"]
            winner = a if ner_covers and a["score"] >= 0.9 else max((last, s), key=lambda x: PRIORITY.get(x["source"], 0))
            merged[-1] = dict(winner)
            merged[-1].update(start=min(last["start"], s["start"]), end=max(last["end"], s["end"]))
        else:
            merged.append(dict(s))
    return sorted(chosen + merged, key=lambda s: s["start"])


def _key(span, text):
    """Identity of a value: the same person or number gets the same placeholder."""
    value = span.get("base") or text[span["start"]:span["end"]]
    return span["type"], re.sub(r"\s+", " ", value).strip().lower()


def pseudonymize(text, spans):
    """Return (masked text, mapping placeholder -> original, entity list without values)."""
    counters, by_key, mapping, entities = {}, {}, {}, []
    out, pos = [], 0
    for s in spans:
        key = _key(s, text)
        if key not in by_key:
            counters[s["type"]] = counters.get(s["type"], 0) + 1
            by_key[key] = f"<{s['type']}_{counters[s['type']]}>"
        ph = by_key[key]
        mapping.setdefault(ph, text[s["start"]:s["end"]])
        out.append(text[pos:s["start"]])
        out.append(ph)
        pos = s["end"]
        entities.append({"type": s["type"], "placeholder": ph, "start": s["start"], "end": s["end"],
                         "source": s["source"], "score": round(s["score"], 3)})
    out.append(text[pos:])
    return "".join(out), mapping, entities


def restore(text, mapping):
    """Replace placeholders with original values; report placeholders that are unknown."""
    unknown = []

    def repl(m):
        ph = m.group(0)
        if ph in mapping:
            return mapping[ph]
        unknown.append(ph)
        return ph

    return PLACEHOLDER_RE.sub(repl, text), unknown
