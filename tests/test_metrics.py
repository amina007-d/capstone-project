"""Unit tests for the strict and lenient metrics used in the PoC."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "poc" / "ner_cpu"))
from metrics import fully_covered, map_label, percentile, score  # noqa: E402

TEXT = "Напиши Ивану Петрову в Астане."
GOLD = {"start": 7, "end": 20, "label": "PER"}  # "Ивану Петрову"


def span(start, end, label="PER"):
    return {"start": start, "end": end, "label": label}


def test_label_mapping():
    assert map_label("B-PERSON") == "PER"
    assert map_label("GPE") == "LOC"
    assert map_label("I-ORGANISATION") == "ORG"
    assert map_label("DATE") is None


def test_full_cover_passes():
    assert fully_covered(TEXT, GOLD, [span(7, 20)])


def test_two_spans_with_space_between_pass():
    assert fully_covered(TEXT, GOLD, [span(7, 12), span(13, 20)])


def test_partial_cover_fails():
    assert not fully_covered(TEXT, GOLD, [span(7, 12)])


def test_wrong_type_fails():
    assert not fully_covered(TEXT, GOLD, [span(7, 20, "LOC")])


def test_score_counts_partial_as_lenient_only():
    prompts = [{"id": "x", "lang": "ru", "text": TEXT, "entities": [GOLD]}]
    table, errors = score(prompts, {"x": [span(7, 12)]})
    assert table["ALL/PER"]["recall_strict"] == 0
    assert table["ALL/PER"]["recall_lenient"] == 1
    assert errors[0]["kind"] == "partial"


def test_score_false_positive_lowers_precision():
    prompts = [{"id": "x", "lang": "ru", "text": TEXT, "entities": [GOLD]}]
    table, _ = score(prompts, {"x": [span(7, 20), span(23, 29, "LOC")]})
    assert table["ALL/ALL"]["precision"] == 0.5


def test_percentile_nearest_rank():
    values = list(range(1, 101))
    assert percentile(values, 95) == 95
    assert percentile(values, 50) == 50
