"""Runs the real NER model. Slow: downloads about 700 MB on first run.

Run with: py -m pytest -m slow
"""
import os

import pytest

pytestmark = pytest.mark.slow


@pytest.fixture(autouse=True)
def ner_on(monkeypatch):
    monkeypatch.setenv("PII_NER", "on")


def test_full_names_in_russian_and_kazakh_are_masked():
    from src.gateway.pseudonymizer import detect, pseudonymize
    for text, name in [("Напиши письмо Елене Смирновой о договоре.", "Смирнов"),
                       ("Айгерім Серіковаға хат жазып бер.", "Серікова")]:
        masked, _, _ = pseudonymize(text, detect(text))
        assert name not in masked, masked
