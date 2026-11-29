"""Testy jednostkowe CreditCardService (Lab 2).

Konwencja nazw: test_<metoda>_<scenariusz>_<oczekiwany_rezultat>
(odpowiednik `Metoda_Scenariusz_OczekiwanyRezultat` z kursu).
Struktura każdego testu: Arrange / Act / Assert.

Odpowiedniki xUnit:
    [Fact]                  -> zwykła funkcja testowa
    [Theory] + [InlineData] -> @pytest.mark.parametrize
"""

import pytest

from application.payments import CreditCardService


@pytest.fixture
def service():
    return CreditCardService()


# ---------------------------------------------------------------------------
# validate_card – przypadki poprawne
# ---------------------------------------------------------------------------


def test_validate_card_valid_number_digits_only_returns_true(service):
    # Arrange
    card_number = "4532289052809181"

    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is True


@pytest.mark.parametrize(
    "card_number",
    [
        "3497 7965 8312 797",
        "345-470-784-783-010",
        "378523393817437",
        "4024-0071-6540-1778",
        "4532 2080 2150 4434",
        "4532289052809181",
        "5530016454538418",
        "5551561443896215",
        "5131208517986691",
    ],
)
def test_validate_card_valid_test_numbers_from_course_returns_true(service, card_number):
    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is True


@pytest.mark.parametrize(
    "card_number",
    [
        "4532 2080 2150 4434",  # spacje
        "4532-2080-2150-4434",  # myślniki
        "4532 2080-2150 4434",  # separatory mieszane
        "  4532208021504434  ",  # spacje na początku i końcu
    ],
)
def test_validate_card_number_with_separators_returns_true(service, card_number):
    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is True


# ---------------------------------------------------------------------------
# validate_card – suma kontrolna (algorytm Luhna)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "card_number",
    [
        "4532289052809182",  # zmieniona ostatnia cyfra
        "5530016454538419",
        "378523393817438",
        "1234567812345678",
    ],
)
def test_validate_card_invalid_checksum_returns_false(service, card_number):
    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is False


# ---------------------------------------------------------------------------
# validate_card – warunki brzegowe długości (13..19 cyfr, ISO/IEC 7812)
# Wszystkie poniższe numery mają POPRAWNĄ sumę kontrolną Luhna,
# więc o wyniku decyduje wyłącznie długość.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("card_number", "expected"),
    [
        ("422222222222", False),  # 12 cyfr – za krótki
        ("4222222222222", True),  # 13 cyfr – minimalna długość
        ("4000000000000000006", True),  # 19 cyfr – maksymalna długość
        ("40000000000000000002", False),  # 20 cyfr – za długi
    ],
)
def test_validate_card_length_boundaries_returns_expected(service, card_number, expected):
    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is expected


def test_validate_card_short_number_passing_luhn_returns_false(service):
    # Arrange – "0" spełnia sumę kontrolną Luhna, ale nie jest numerem karty
    card_number = "0"

    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is False


# ---------------------------------------------------------------------------
# validate_card – niedozwolone znaki i puste wartości
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "card_number",
    [
        "4532a08021504434",  # litera
        "ABCDEFGHIJKLMNOP",  # same litery
        "4532.2080.2150.4434",  # niedozwolony separator: kropka
        "4532/2080/2150/4434",  # niedozwolony separator: ukośnik
        "4532_2080_2150_4434",  # niedozwolony separator: podkreślenie
        "４５３２２８９０５２８０９１８１",  # cyfry pełnej szerokości (Unicode)
        "٤٥٣٢٢٨٩٠٥٢٨٠٩١٨١",  # cyfry arabsko-indyjskie (Unicode)
    ],
)
def test_validate_card_invalid_characters_returns_false(service, card_number):
    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is False


@pytest.mark.parametrize("card_number", ["", "   ", "\t\n", "----", " - - ", None])
def test_validate_card_empty_or_separators_only_returns_false(service, card_number):
    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is False


# ---------------------------------------------------------------------------
# get_card_type – rozpoznawanie wydawcy po prefiksie (IIN/BIN) i długości
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("card_number", "expected"),
    [
        # numery z tabeli w treści zadania
        ("3497 7965 8312 797", "American Express"),
        ("345-470-784-783-010", "American Express"),
        ("378523393817437", "American Express"),
        ("4024-0071-6540-1778", "Visa"),
        ("4532 2080 2150 4434", "Visa"),
        ("4532289052809181", "Visa"),
        ("5530016454538418", "MasterCard"),
        ("5551561443896215", "MasterCard"),
        ("5131208517986691", "MasterCard"),
    ],
)
def test_get_card_type_course_test_numbers_returns_issuer(service, card_number, expected):
    # Act
    result = service.get_card_type(card_number)

    # Assert
    assert result == expected


@pytest.mark.parametrize(
    ("card_number", "expected"),
    [
        ("4222222222222", "Visa"),  # 13 cyfr
        ("4000000000000000006", "Visa"),  # 19 cyfr
        ("6011111111111117", "Discover"),
        ("6221260000000000", "Discover"),  # początek zakresu 622126
        ("6221300000000000", "Discover"),  # środek zakresu 622126–622925
        ("6229250000000000", "Discover"),  # koniec zakresu 622925
        ("3530111333300000", "JCB"),
        ("30569309025904", "Diners Club"),
        ("6759649826438453", "Maestro"),
    ],
)
def test_get_card_type_other_issuers_returns_issuer(service, card_number, expected):
    # Act
    result = service.get_card_type(card_number)

    # Assert
    assert result == expected


@pytest.mark.parametrize(
    "card_number",
    [
        "2221000000000009",  # początek zakresu 2221–2720
        "2500000000000001",
        "2720999999999996",  # koniec zakresu 2221–2720
    ],
)
def test_get_card_type_mastercard_2_series_returns_mastercard(service, card_number):
    # Act
    result = service.get_card_type(card_number)

    # Assert
    assert result == "MasterCard"


@pytest.mark.parametrize(
    "card_number",
    [
        "2220999999999999",  # tuż przed zakresem MasterCard 2-series
        "2721000000000000",  # tuż za zakresem MasterCard 2-series
        "1234567812345670",  # nieznany prefiks
        "453228905280918",  # prefiks Visa, ale 15 cyfr (Visa: 13, 16 lub 19)
    ],
)
def test_get_card_type_unknown_prefix_or_length_returns_unknown(service, card_number):
    # Act
    result = service.get_card_type(card_number)

    # Assert
    assert result == "Unknown"


@pytest.mark.parametrize("card_number", ["", "   ", None, "4532a08021504434"])
def test_get_card_type_empty_or_invalid_input_returns_unknown(service, card_number):
    # Act
    result = service.get_card_type(card_number)

    # Assert
    assert result == "Unknown"
