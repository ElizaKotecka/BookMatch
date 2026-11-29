"""Walidacja numeru karty płatniczej i rozpoznawanie wydawcy (Lab 2).

Kryteria akceptacyjne z historyjki użytkownika:
* numer ma od 13 do 19 cyfr (ISO/IEC 7812),
* dozwolone są same cyfry albo cyfry rozdzielone spacjami lub myślnikami,
* suma kontrolna jest weryfikowana algorytmem Luhna,
* wydawca jest rozpoznawany po prefiksie (IIN/BIN) i długości numeru.
"""

import re

MIN_LENGTH = 13
MAX_LENGTH = 19

# Dozwolony format wejścia: wyłącznie cyfry ASCII, spacje i myślniki.
# (str.isdigit() w Pythonie – podobnie jak char.IsDigit w C# – akceptuje też
# cyfry Unicode, np. „４” lub „٤”, dlatego używamy jawnego zakresu [0-9].)
_ALLOWED_INPUT = re.compile(r"[0-9 \-]+")
_SEPARATORS = re.compile(r"[ \-]")

# Kolejność ma znaczenie: Discover (6011, 65, 644–649, 622126–622925)
# musi być sprawdzony przed Maestro, którego wzorzec obejmuje cały prefiks 6.
_CARD_TYPE_PATTERNS = (
    ("Visa", re.compile(r"4(\d{12}|\d{15}|\d{18})")),
    # 51–55 lub 2221–2720, zawsze 16 cyfr
    ("MasterCard", re.compile(r"(5[1-5]\d{2}|222[1-9]|22[3-9]\d|2[3-6]\d{2}|27[01]\d|2720)\d{12}")),
    ("American Express", re.compile(r"3[47]\d{13}")),
    # 6011, 65, 644–649 lub 622126–622925, zawsze 16 cyfr
    ("Discover", re.compile(r"(6011|65\d{2}|64[4-9]\d)\d{12}|622(12[6-9]|1[3-9]\d|[2-8]\d{2}|9[01]\d|92[0-5])\d{10}")),
    ("JCB", re.compile(r"(352[89]|35[3-8]\d)\d{12}")),
    ("Diners Club", re.compile(r"3(0[0-5]|[68]\d)\d{11}")),
    ("Maestro", re.compile(r"(50|5[6-9]|6\d)\d{10,17}")),
)

UNKNOWN_CARD_TYPE = "Unknown"


class CreditCardService:
    def validate_card(self, card_number: str | None) -> bool:
        """Zwraca True, jeśli numer ma poprawny format, długość i sumę kontrolną."""
        digits = self._normalize(card_number)
        if digits is None or not MIN_LENGTH <= len(digits) <= MAX_LENGTH:
            return False
        return self._passes_luhn(digits)

    def get_card_type(self, card_number: str | None) -> str:
        """Zwraca nazwę wydawcy karty lub "Unknown".

        Metoda rozpoznaje wydawcę wyłącznie po prefiksie i długości –
        nie sprawdza sumy kontrolnej (do tego służy validate_card).
        """
        digits = self._normalize(card_number)
        if digits is None:
            return UNKNOWN_CARD_TYPE
        for card_type, pattern in _CARD_TYPE_PATTERNS:
            if pattern.fullmatch(digits):
                return card_type
        return UNKNOWN_CARD_TYPE

    @staticmethod
    def _normalize(card_number: str | None) -> str | None:
        """Usuwa separatory. Zwraca None dla pustego lub niepoprawnego wejścia."""
        if card_number is None:
            return None
        stripped = card_number.strip()
        if not _ALLOWED_INPUT.fullmatch(stripped):
            return None
        digits = _SEPARATORS.sub("", stripped)
        return digits or None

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
