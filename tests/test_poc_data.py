"""Checks that the PoC test set is correct and reproducible."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "poc" / "ner_cpu" / "data"))
import generate  # noqa: E402


def test_spans_match_text():
    prompts, _ = generate.build()
    for p in prompts:
        for e in p["entities"]:
            assert p["text"][e["start"]:e["end"]] == e["text"], p["id"]


def test_spans_do_not_overlap():
    prompts, _ = generate.build()
    for p in prompts:
        spans = sorted((e["start"], e["end"]) for e in p["entities"])
        assert all(a[1] <= b[0] for a, b in zip(spans, spans[1:])), p["id"]


def test_no_unfilled_slots():
    prompts, long_texts = generate.build()
    assert not any("{" in p["text"] for p in prompts + long_texts)


def test_generation_is_deterministic():
    assert generate.build() == generate.build()


def test_languages_are_balanced():
    prompts, long_texts = generate.build()
    for lang in ("kk", "ru", "mixed"):
        assert sum(p["lang"] == lang for p in prompts) == 66
        assert sum(p["lang"] == lang for p in long_texts) == generate.LONG_PER_LANG


def test_latency_texts_have_target_length():
    _, long_texts = generate.build()
    assert all(len(p["text"]) == generate.LONG_TARGET for p in long_texts)


def test_inflected_kazakh_forms_are_present():
    prompts, _ = generate.build()
    names = {e["text"] for p in prompts for e in p["entities"]}
    assert any(n.endswith(("қа", "ға")) for n in names)
    assert any(n.endswith(("тың", "ның")) for n in names)
