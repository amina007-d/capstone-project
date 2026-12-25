"""Pseudonymization, consistency, restoration and expiry (without the NER model)."""
from src.gateway.pseudonymizer import detect, pseudonymize, restore
from src.gateway.store import InMemoryStore
from tests.test_recognizers import VALID_IIN


def run(text):
    return pseudonymize(text, detect(text, use_ner=False))


def test_values_are_replaced_and_restored():
    text = f"Айгерімге хат жаз, ИИН {VALID_IIN}, email a@example.kz"
    masked, mapping, entities = run(text)
    assert VALID_IIN not in masked and "Айгерім" not in masked and "a@example.kz" not in masked
    assert {e["type"] for e in entities} == {"PERSON", "IIN", "EMAIL"}
    restored, unknown = restore(masked, mapping)
    assert restored == text and unknown == []


def test_same_name_in_different_cases_gets_one_placeholder():
    masked, mapping, _ = run("Айгерімге жаз. Айгерімнің өтініші дайын.")
    assert masked.count("<PERSON_1>") == 2 and "<PERSON_2>" not in masked


def test_entities_contain_no_original_values():
    _, _, entities = run(f"ИИН {VALID_IIN}")
    assert all(VALID_IIN not in str(v) for e in entities for v in e.values())


def test_unknown_placeholder_is_reported():
    text, unknown = restore("Hello <PERSON_7>", {"<PERSON_1>": "Айгерім"})
    assert text == "Hello <PERSON_7>" and unknown == ["<PERSON_7>"]


def test_rule_wins_over_overlapping_name():
    spans = detect("Ерлан erlan@example.kz", use_ner=False)
    assert [s["type"] for s in spans] == ["PERSON", "EMAIL"]


def test_mapping_expires():
    now = [0.0]
    store = InMemoryStore(ttl_seconds=900, clock=lambda: now[0])
    sid = store.put({"<PERSON_1>": "Айгерім"})
    assert store.get(sid) == {"<PERSON_1>": "Айгерім"}
    now[0] = 901
    assert store.get(sid) is None


def test_full_kazakh_name_is_masked_as_a_whole():
    masked, _, _ = run("Айгерім Серіковаға хат жаз.")
    assert "Серікова" not in masked and masked.startswith("<PERSON_1>")


def test_russian_inflected_full_name_after_known_first_name():
    masked, _, _ = run("Напиши письмо Данияру Касымову.")
    assert "Касымов" not in masked


def test_gazetteer_and_ner_spans_are_merged():
    from src.gateway import pseudonymizer
    text = "Айгерім Серіковаға хат жаз."
    ner_span = {"start": 0, "end": 18, "type": "PERSON", "source": "ner", "score": 0.95}
    orig = pseudonymizer.ner.find_entities
    pseudonymizer.ner.find_entities = lambda t: [ner_span]
    try:
        spans = detect(text, use_ner=True)
    finally:
        pseudonymizer.ner.find_entities = orig
    assert [(s["start"], s["end"]) for s in spans] == [(0, 18)]


def test_organization_is_expanded_to_quotes():
    from src.gateway.pseudonymizer import _expand_to_quotes
    text = "ТОО «Дала Логистик» просит"
    span = {"start": 10, "end": 18, "type": "ORGANIZATION", "source": "ner", "score": 0.9}
    assert text[slice(*[_expand_to_quotes(text, span)[k] for k in ("start", "end")])] == "Дала Логистик"


def test_city_recognized_by_ner_is_not_a_name():
    from src.gateway import pseudonymizer
    text = "Встреча в Алматы завтра."
    loc = {"start": 10, "end": 16, "type": "LOCATION", "source": "ner", "score": 0.99}
    orig = pseudonymizer.ner.find_entities
    pseudonymizer.ner.find_entities = lambda t: [loc]
    try:
        spans = detect(text, use_ner=True)
    finally:
        pseudonymizer.ner.find_entities = orig
    assert [(s["type"], s["start"], s["end"]) for s in spans] == [("LOCATION", 10, 16)]
