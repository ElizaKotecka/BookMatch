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
        "4532 2080 2150 4434",  # spacje
        "4532-2080-2150-4434",  # myślniki
        "4532 2080-2150 4434",  # spacje i myślniki
    ],
)
def test_validate_card_number_with_separators_returns_true(service, card_number):
    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is True


def test_validate_card_invalid_checksum_returns_false(service):
    # Arrange - zmieniona ostatnia cyfra poprawnego numeru
    card_number = "4532289052809182"

    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is False


# Wszystkie numery mają poprawną sumę Luhna, więc o wyniku decyduje tylko długość.
@pytest.mark.parametrize(
    ("card_number", "expected"),
    [
        ("422222222222", False),  # 12 cyfr - za krótki
        ("4222222222222", True),  # 13 cyfr - minimum
        ("4000000000000000006", True),  # 19 cyfr - maksimum
        ("40000000000000000002", False),  # 20 cyfr - za długi
    ],
)
def test_validate_card_length_boundaries_returns_expected(service, card_number, expected):
    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is expected


@pytest.mark.parametrize(
    "card_number",
    [
        "4532a08021504434",  # litera
        "ABCDEFGHIJKLMNOP",  # same litery
        "4532.2080.2150.4434",  # niedozwolony separator
    ],
)
def test_validate_card_invalid_characters_returns_false(service, card_number):
    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is False


@pytest.mark.parametrize("card_number", ["", "   ", None])
def test_validate_card_empty_input_returns_false(service, card_number):
    # Act
    result = service.validate_card(card_number)

    # Assert
    assert result is False


@pytest.mark.parametrize(
    ("card_number", "expected"),
    [
        # numery z tabeli w treści zadania
        ("3497 7965 8312 797", "American Express"),
        ("4024-0071-6540-1778", "Visa"),
        ("5530016454538418", "MasterCard"),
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
        ("2221000000000009", "MasterCard"),  # seria 2221-2720
        ("6011111111111117", "Discover"),
        ("6221260000000000", "Discover"),  # zakres 622126-622925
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


@pytest.mark.parametrize("card_number", ["1234567812345670", "", None])
def test_get_card_type_unknown_prefix_or_empty_input_returns_unknown(service, card_number):
    # Act
    result = service.get_card_type(card_number)

    # Assert
    assert result == "Unknown"
