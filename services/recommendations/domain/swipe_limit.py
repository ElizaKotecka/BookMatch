"""Strategia dziennego limitu (wzorzec Strategy z AA Lab 2).
Zamiast ifa "czy czytelnik ma Premium" w agregacie przekazujemy obiekt strategii.
"""

from typing import Protocol

FREE_DAILY_LIMIT = 20


class SwipeLimitPolicy(Protocol):
    def daily_limit(self) -> int | None:
        """Zwraca limit decyzji na dzień albo None, gdy limitu nie ma."""


class FreeReaderLimit:
    def __init__(self, limit: int = FREE_DAILY_LIMIT):
        self._limit = limit

    def daily_limit(self) -> int | None:
        return self._limit


class PremiumNoLimit:
    def daily_limit(self) -> int | None:
        return None
