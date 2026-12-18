"""Walidacja numeru karty płatniczej i rozpoznawanie wydawcy (Lab 2).

Kryteria akceptacyjne z historyjki użytkownika:
* numer ma od 13 do 19 cyfr,
* dozwolone są same cyfry albo cyfry rozdzielone spacjami lub myślnikami,
* suma kontrolna jest sprawdzana algorytmem Luhna,
* wydawca jest rozpoznawany po początkowych cyfrach i długości numeru.
"""

import re

MIN_LENGTH = 13
MAX_LENGTH = 19
UNKNOWN_CARD_TYPE = "Unknown"

# Wzorce na podstawie materiałów do zajęć. MasterCard (seria 2221-2720) i Discover (622126-622925)
# są poprawione, bo wersje z materiałów nie przechodziły testów.
# Kolejność ma znaczenie: Discover trzeba sprawdzić przed Maestro, bo Maestro obejmuje cały prefiks 6.
CARD_TYPE_PATTERNS = [
    ("Visa", r"4(\d{12}|\d{15}|\d{18})"),
    ("MasterCard", r"(5[1-5]\d{2}|222[1-9]|22[3-9]\d|2[3-6]\d{2}|27[01]\d|2720)\d{12}"),
    ("American Express", r"3[47]\d{13}"),
    ("Discover", r"(6011|65\d{2}|64[4-9]\d)\d{12}|622(12[6-9]|1[3-9]\d|[2-8]\d{2}|9[01]\d|92[0-5])\d{10}"),
    ("JCB", r"(352[89]|35[3-8]\d)\d{12}"),
    ("Diners Club", r"3(0[0-5]|[68]\d)\d{11}"),
    ("Maestro", r"(50|5[6-9]|6\d)\d{10,17}"),
]


class CreditCardService:
    def validate_card(self, card_number: str | None) -> bool:
        digits = self._remove_separators(card_number)
        if digits is None:
            return False
        if len(digits) < MIN_LENGTH or len(digits) > MAX_LENGTH:
            return False
        return self._passes_luhn(digits)

    def get_card_type(self, card_number: str | None) -> str:
        digits = self._remove_separators(card_number)
        if digits is None:
            return UNKNOWN_CARD_TYPE
        for card_type, pattern in CARD_TYPE_PATTERNS:
            if re.fullmatch(pattern, digits):
                return card_type
        return UNKNOWN_CARD_TYPE

    @staticmethod
    def _remove_separators(card_number: str | None) -> str | None:
        """Usuwa spacje i myślniki. Zwraca None, jeśli zostało coś innego niż cyfry."""
        if card_number is None:
            return None
        digits = card_number.replace(" ", "").replace("-", "")
        if not re.fullmatch(r"[0-9]+", digits):
            return None
        return digits

    @staticmethod
    def _passes_luhn(digits: str) -> bool:
        total = 0
        for position, char in enumerate(reversed(digits)):
            digit = int(char)
            if position % 2 == 1:  # co druga cyfra od prawej
                digit *= 2
                if digit > 9:
                    digit -= 9
            total += digit
        return total % 10 == 0
