"""Recognizers: valid identifiers are found, invalid ones are not."""
from src.gateway.recognizers import find_identifiers, iban_ok, iin_check_digit, is_valid_iin, luhn_ok


def make_iin(first11):
    """Build a valid synthetic IIN from 11 digits (birth date 1990-01-15, male, 20th century)."""
    return first11 + str(iin_check_digit(first11))


VALID_IIN = make_iin("90011530012")


def types(text):
    return [s["type"] for s in find_identifiers(text)]


def test_valid_iin_is_found():
    assert is_valid_iin(VALID_IIN)
    assert types(f"ИИН {VALID_IIN}") == ["IIN"]


def test_wrong_check_digit_is_rejected():
    bad = VALID_IIN[:11] + str((int(VALID_IIN[11]) + 1) % 10)
    assert not is_valid_iin(bad)
    assert types(f"номер {bad}") == []


def test_impossible_birth_date_is_rejected():
    first11 = "90133130012"  # month 13
    check = iin_check_digit(first11)
    assert check is None or not is_valid_iin(first11 + str(check))


def test_card_with_luhn():
    assert luhn_ok("4111111111111111")
    assert types("карта 4111 1111 1111 1111") == ["CARD"]
    assert types("карта 4111 1111 1111 1112") == []


def test_kz_iban_checksum():
    iban = "KZ86125KZT5004100100"
    assert iban_ok(iban)
    assert types(f"счёт {iban}") == ["IBAN"]
    assert not iban_ok("KZ87125KZT5004100100")


def test_phone_formats():
    for p in ["+7 701 234 56 78", "8(777)1234567", "+7-747-123-45-67"]:
        assert types(f"тел. {p}") == ["PHONE"], p


def test_email():
    assert types("пишите на aigerim.s@example.kz") == ["EMAIL"]


def test_plain_numbers_are_ignored():
    assert types("заказ 2024 на сумму 150000 тенге, договор 15/3") == []
