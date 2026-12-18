"""Obiekty wartości kontekstu Przeglądanie i rekomendacje (niemutowalne - frozen=True)."""

from dataclasses import dataclass
from datetime import date
from enum import Enum
from uuid import UUID

from .exceptions import DailySwipeLimitExceededException


@dataclass(frozen=True)
class DailySwipeQuota:
    """Ile decyzji (polubień + odrzuceń) czytelnik podjął danego dnia."""

    day: date
    used: int
    limit: int

    def __post_init__(self):
        if self.used < 0:
            raise ValueError("used cannot be negative")
        if self.limit <= 0:
            raise ValueError("limit must be greater than 0")
        if self.used > self.limit:
            raise ValueError("used cannot be greater than limit")

    def register_decision(self) -> "DailySwipeQuota":
        if self.used >= self.limit:
            raise DailySwipeLimitExceededException(self.limit)
        return DailySwipeQuota(day=self.day, used=self.used + 1, limit=self.limit)


class DecisionType(Enum):
    LIKE = "like"
    REJECT = "reject"


@dataclass(frozen=True)
class SwipeDecision:
    """Jedna decyzja czytelnika o książce (polubienie albo odrzucenie)."""

    book_id: UUID
    type: DecisionType
