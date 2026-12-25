"""Generate the fixed synthetic test set for the NER PoC.

All names, organizations and texts are fictitious. Each prompt records the
character spans of the personal data it contains, so no manual annotation is
needed. The output is deterministic for a given seed.

Usage: py poc/ner_cpu/data/generate.py
"""
import json
import random
import re
from pathlib import Path

SEED = 42
OUT = Path(__file__).parent
LONG_TARGET = 2000  # characters per text in the latency set
LONG_PER_LANG = 20

# Kazakh full names: only the surname is inflected.
# Male surnames in -ов: dat +қа, gen +тың, acc +ты; female in -ова: +ға, +ның, +ны.
KK_MALE = [("Нұрлан", "Ахметов"), ("Асқар", "Жұмабеков"), ("Дәурен", "Сұлтанов"),
           ("Ерлан", "Тоқтаров"), ("Бекзат", "Омаров"), ("Мұрат", "Сейітов")]
KK_FEMALE = [("Айгерім", "Серікова"), ("Мадина", "Қасымова"), ("Сәуле", "Нұрланова"),
             ("Жанар", "Бекова"), ("Әсем", "Төлеуова"), ("Гүлнар", "Сапарова")]
KK_SUFFIX = {"male": {"nom": "", "dat": "қа", "gen": "тың", "acc": "ты"},
             "female": {"nom": "", "dat": "ға", "gen": "ның", "acc": "ны"}}

# Kazakh first names alone, written out by hand: nom, dat, gen, acc.
KK_FIRST = {
    "Нұрлан": ("Нұрланға", "Нұрланның", "Нұрланды"),
    "Асқар": ("Асқарға", "Асқардың", "Асқарды"),
    "Дәурен": ("Дәуренге", "Дәуреннің", "Дәуренді"),
    "Ерлан": ("Ерланға", "Ерланның", "Ерланды"),
    "Бекзат": ("Бекзатқа", "Бекзаттың", "Бекзатты"),
    "Мұрат": ("Мұратқа", "Мұраттың", "Мұратты"),
    "Айгерім": ("Айгерімге", "Айгерімнің", "Айгерімді"),
    "Мадина": ("Мадинаға", "Мадинаның", "Мадинаны"),
    "Сәуле": ("Сәулеге", "Сәуленің", "Сәулені"),
    "Жанар": ("Жанарға", "Жанардың", "Жанарды"),
    "Әсем": ("Әсемге", "Әсемнің", "Әсемді"),
    "Гүлнар": ("Гүлнарға", "Гүлнардың", "Гүлнарды"),
}

# Russian full names: nom, dat, gen, ins.
RU_PER = [
    ("Иван Петров", "Ивану Петрову", "Ивана Петрова", "Иваном Петровым"),
    ("Дмитрий Кузнецов", "Дмитрию Кузнецову", "Дмитрия Кузнецова", "Дмитрием Кузнецовым"),
    ("Сергей Волков", "Сергею Волкову", "Сергея Волкова", "Сергеем Волковым"),
    ("Нурлан Ахметов", "Нурлану Ахметову", "Нурлана Ахметова", "Нурланом Ахметовым"),
    ("Данияр Касымов", "Данияру Касымову", "Данияра Касымова", "Данияром Касымовым"),
    ("Тимур Омаров", "Тимуру Омарову", "Тимура Омарова", "Тимуром Омаровым"),
    ("Елена Смирнова", "Елене Смирновой", "Елены Смирновой", "Еленой Смирновой"),
    ("Ольга Иванова", "Ольге Ивановой", "Ольги Ивановой", "Ольгой Ивановой"),
    ("Наталья Морозова", "Наталье Морозовой", "Натальи Морозовой", "Натальей Морозовой"),
    ("Айгерим Серикова", "Айгерим Сериковой", "Айгерим Сериковой", "Айгерим Сериковой"),
    ("Жанна Омарова", "Жанне Омаровой", "Жанны Омаровой", "Жанной Омаровой"),
    ("Мадина Касымова", "Мадине Касымовой", "Мадины Касымовой", "Мадиной Касымовой"),
]
RU_FIRST_DAT = ["Ивану", "Дмитрию", "Сергею", "Нурлану", "Данияру", "Тимуру",
                "Елене", "Ольге", "Наталье", "Айгерим", "Жанне", "Мадине"]

# Cities: Kazakh nom, loc, dat; Russian nom, loc (после «в»), gen (после «из»).
KK_LOC = [("Алматы", "Алматыда", "Алматыға"), ("Астана", "Астанада", "Астанаға"),
          ("Шымкент", "Шымкентте", "Шымкентке"), ("Қарағанды", "Қарағандыда", "Қарағандыға"),
          ("Ақтөбе", "Ақтөбеде", "Ақтөбеге"), ("Павлодар", "Павлодарда", "Павлодарға")]
RU_LOC = [("Алматы", "Алматы", "Алматы"), ("Астана", "Астане", "Астаны"),
          ("Шымкент", "Шымкенте", "Шымкента"), ("Караганда", "Караганде", "Караганды"),
          ("Актобе", "Актобе", "Актобе"), ("Павлодар", "Павлодаре", "Павлодара")]

# Fictitious organizations; the span is the name without the legal form or quotes.
KK_ORG = ["Дала Логистик", "Сарыарқа Энерго", "Алтын Дән", "Көктем Сервис"]
RU_ORG = ["Дала Логистик", "Сарыарка Энерго", "Алтын Зерно", "Степной Сервис"]

TEMPLATES = {
    "kk": [
        "{KKPER:dat} ресми хат жазып бер, келісімшарт келесі аптада аяқталады деп ескерт.",
        "Мына мәтінді қысқаша түйіндеп бер: {KKPER:nom} {KKLOC:loc} жұмыс істейді және жобаны басқарады.",
        "{KKFIRST:gen} өтінішіне сыпайы жауап дайында.",
        "«{KKORG}» ЖШС директоры {KKPER:nom} кездесуді ертеңге ауыстыруды сұрады. Жауап жаз.",
        "{KKPER:acc} жиналысқа шақыратын хабарлама құрастыр.",
        "Студент {KKPER:nom} емтиханды қайта тапсырғысы келеді. Деканатқа өтініш жазып бер.",
        "{KKLOC:dat} іссапарға баратын {KKPER:dat} арналған жоспар құр.",
        "Клиент {KKPER:nom} тапсырыстың кешігуіне шағымданды. Кешірім хат жаз.",
        "{KKFIRST:dat} туған күнімен құттықтау жаз, ол «{KKORG}» компаниясында істейді.",
        "Мұғалім {KKPER:nom} сабақ кестесін жіберді. Оны кесте түрінде ретте.",
        "{KKPER:gen} түйіндемесін тексеріп, қателерін түзет.",
        "Бүгін {KKLOC:loc} {KKFIRST:nom} және {KKPER:nom} келіссөз жүргізеді. Хаттама дайында.",
        "Есепті қысқартып, негізгі үш ойды жаз.",
        "Информатика сабағына жоспар құрып бер, ұзақтығы 45 минут.",
    ],
    "ru": [
        "Напиши официальное письмо {RUPER:dat} о продлении договора.",
        "Сократи текст: {RUPER:nom} работает в ТОО «{RUORG}» в {RULOC:loc} и отвечает за закупки.",
        "Подготовь вежливый ответ на жалобу {RUPER:gen}.",
        "Составь протокол встречи с {RUPER:ins}.",
        "Клиент {RUPER:nom} из {RULOC:gen} просит перенести поставку. Напиши ответ.",
        "Переведи на казахский: «{RUPER:nom}, ваша заявка принята».",
        "Напомни {RUPER:dat}, что отчёт для ТОО «{RUORG}» нужно сдать до пятницы.",
        "{RUPER:nom} отправляет нам счёт каждый месяц. Составь шаблон ответа.",
        "Проверь резюме {RUPER:gen} и исправь ошибки.",
        "В {RULOC:loc} пройдёт встреча с {RUPER:ins} и {RUPER:ins}. Напиши повестку.",
        "Напиши короткое сообщение {RUFIRST:dat} с поздравлением.",
        "Руководитель отдела {RUPER:nom} из АО «{RUORG}» запрашивает данные. Подготовь ответ.",
        "Сделай краткое резюме отчёта о продажах за квартал.",
        "Объясни простыми словами, как работает протокол HTTPS.",
    ],
    "mixed": [
        "{KKPER:dat} письмо жаз, скажи что встреча переносится на завтра.",
        "Привет! Мне нужно {KKPER:gen} өтінішіне жауап, сделай вежливо.",
        "Кеше {KKLOC:loc} встретились с {RUPER:ins}, протокол дайындап бер.",
        "Пожалуйста, {RUPER:dat} хат жаз про оплату счёта от ТОО «{RUORG}».",
        "Write a short email to {RUPER:nom} about the meeting in {RULOC:nom}.",
        "Summarize: {KKPER:nom} «{KKORG}» компаниясында менеджер, работает с клиентами.",
        "{KKFIRST:dat} құттықтау жаз, она из {RULOC:gen}.",
        "Translate to English: {KKPER:nom} {KKLOC:loc} тұрады, телефон потом скину.",
        "Менеджер {RUPER:nom} просит отчёт, бүгін кешке дейін жіберу керек.",
        "Draft a reply to {KKPER:nom}: мы получили ваше заявление, жауап 3 күнде келеді.",
        "{KKPER:nom} и {RUPER:nom} будут на встрече в {RULOC:loc}, повестка керек.",
        "Мына хатты исправь: Құрметті {KKPER:nom}, сіздің тапсырысыңыз отправлен.",
        "Мына мәтінді на английский переведи, пожалуйста.",
        "Сделай план урока по информатике, 45 минут, қазақша.",
    ],
}
FILLS_WITH_ENTITIES = 5
FILLS_WITHOUT_ENTITIES = 3
SLOT = re.compile(r"\{([A-Z]+)(?::([a-z]+))?\}")


def kk_person(rng, case):
    gender = rng.choice(["male", "female"])
    first, last = rng.choice(KK_MALE if gender == "male" else KK_FEMALE)
    return f"{first} {last}{KK_SUFFIX[gender][case]}", "PER", f"{first} {last}"


def fill(rng, kind, case):
    """Return (surface text, type, identity) for one slot."""
    if kind == "KKPER":
        return kk_person(rng, case)
    if kind == "KKFIRST":
        name = rng.choice(list(KK_FIRST))
        forms = {"nom": name, "dat": KK_FIRST[name][0], "gen": KK_FIRST[name][1], "acc": KK_FIRST[name][2]}
        return forms[case], "PER", name
    if kind == "RUPER":
        row = rng.choice(RU_PER)
        return row[{"nom": 0, "dat": 1, "gen": 2, "ins": 3}[case]], "PER", row[0]
    if kind == "RUFIRST":
        return rng.choice(RU_FIRST_DAT), "PER", None
    if kind == "KKLOC":
        row = rng.choice(KK_LOC)
        return row[{"nom": 0, "loc": 1, "dat": 2}[case]], "LOC", row[0]
    if kind == "RULOC":
        row = rng.choice(RU_LOC)
        return row[{"nom": 0, "loc": 1, "gen": 2}[case]], "LOC", row[0]
    if kind == "KKORG":
        name = rng.choice(KK_ORG)
        return name, "ORG", name
    if kind == "RUORG":
        name = rng.choice(RU_ORG)
        return name, "ORG", name
    raise ValueError(kind)


def render(rng, template):
    """Fill a template; the same person never appears twice in one prompt."""
    for _ in range(100):
        text, spans, seen, pos = "", [], set(), 0
        ok = True
        for m in SLOT.finditer(template):
            text += template[pos:m.start()]
            surface, label, ident = fill(rng, m.group(1), m.group(2) or "nom")
            if ident is not None and (label, ident) in seen:
                ok = False
                break
            seen.add((label, ident))
            spans.append({"start": len(text), "end": len(text) + len(surface), "label": label, "text": surface})
            text += surface
            pos = m.end()
        if ok:
            return text + template[pos:], spans
    raise RuntimeError(f"cannot fill {template}")


def build():
    rng = random.Random(SEED)
    prompts = []
    for lang, templates in TEMPLATES.items():
        for t_id, template in enumerate(templates):
            n = FILLS_WITH_ENTITIES if SLOT.search(template) else FILLS_WITHOUT_ENTITIES
            for k in range(n):
                text, spans = render(rng, template)
                prompts.append({"id": f"{lang}-{t_id:02d}-{k}", "lang": lang, "text": text, "entities": spans})
    long_texts = []
    for lang in TEMPLATES:
        pool = [p for p in prompts if p["lang"] == lang]
        for i in range(LONG_PER_LANG):
            parts = []
            while sum(len(x) + 1 for x in parts) < LONG_TARGET:
                parts.append(rng.choice(pool)["text"])
            long_texts.append({"id": f"long-{lang}-{i:02d}", "lang": lang, "text": " ".join(parts)[:LONG_TARGET]})
    return prompts, long_texts


def main():
    prompts, long_texts = build()
    with open(OUT / "test_prompts.jsonl", "w", encoding="utf-8") as f:
        for p in prompts:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    with open(OUT / "latency_texts.jsonl", "w", encoding="utf-8") as f:
        for p in long_texts:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    n_ent = sum(len(p["entities"]) for p in prompts)
    print(f"{len(prompts)} prompts, {n_ent} entities, {len(long_texts)} latency texts")


if __name__ == "__main__":
    main()
