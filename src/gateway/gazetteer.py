"""Kazakh first names with case suffixes.

The PoC showed that the NER model misses Kazakh first names written alone with a
case ending («Айгерімге», «Дәуреннің»). This list covers that gap. It must not be
used to build evaluation data, otherwise the evaluation would leak.
"""
import re

KAZAKH_FIRST_NAMES = [
    "Айгерім", "Айгүл", "Айжан", "Айдана", "Аружан", "Асель", "Әсел", "Әсем", "Балжан", "Гүлнар",
    "Гүлмира", "Динара", "Жанар", "Жансая", "Зарина", "Ләззат", "Мадина", "Меруерт", "Назерке",
    "Сәуле", "Томирис", "Ұлжан", "Шынар", "Әйгерім", "Алмас", "Асқар", "Асхат", "Ақжол", "Бауыржан",
    "Бекзат", "Болат", "Дамир", "Данияр", "Дәурен", "Ерлан", "Ержан", "Ербол", "Қайрат", "Қанат",
    "Мұрат", "Мұхтар", "Нұрлан", "Нұрсұлтан", "Рустем", "Самат", "Серік", "Талғат", "Тимур",
    "Нұржан", "Ақбота", "Ерасыл", "Әлихан", "Алмат", "Ғинаят",
]

# Dative, genitive, accusative, locative, ablative and instrumental endings.
SUFFIXES = [
    "ға", "ге", "қа", "ке", "на", "не",
    "ның", "нің", "дың", "дің", "тың", "тің",
    "ны", "ні", "ды", "ді", "ты", "ті", "н",
    "да", "де", "та", "те", "нда", "нде",
    "дан", "ден", "тан", "тен", "нан", "нен",
    "мен", "бен", "пен",
    # Russian case endings of the same names: Данияру, Данияром, Мадине, Мадиной.
    "у", "а", "ом", "ем", "е", "ой", "ы", "ю", "я",
]

_NAMES = "|".join(sorted(map(re.escape, KAZAKH_FIRST_NAMES), key=len, reverse=True))
_SUFFIX = "|".join(sorted(map(re.escape, SUFFIXES), key=len, reverse=True))
NAME_RE = re.compile(rf"(?<!\w)({_NAMES})(?:{_SUFFIX})?(?!\w)")
# A surname right after a known first name: -ов/-ев/-ин(а), -ұлы/-қызы, with an optional case ending.
_UP = "А-ЯЁӘҒҚҢӨҰҮҺІ"
SURNAME_RE = re.compile(rf"\s+[{_UP}][\w-]*?(?:ова|ева|ина|ов|ев|ин|ұлы|қызы)(?:{_SUFFIX}|у|ым|ой|ым|а)?(?!\w)")


def find_names(text):
    """Spans of Kazakh first names; the base form is kept for consistent pseudonyms."""
    spans = []
    for m in NAME_RE.finditer(text):
        span = {"start": m.start(), "end": m.end(), "type": "PERSON", "source": "gazetteer",
                "score": 0.9, "base": m.group(1)}
        sur = SURNAME_RE.match(text, m.end())
        if sur:
            span["end"] = sur.end()
            span.pop("base")  # the full name is its own identity
        spans.append(span)
    return spans
