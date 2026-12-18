"""Wyjątki domenowe kontekstu Przeglądanie i rekomendacje.
Odpowiadają czerwonym karteczkom (Hot Spot) z tablicy Event Storming.
W domenie nie ma kodów HTTP - na kody HTTP tłumaczy je dopiero warstwa prezentacji.
"""

from datetime import date
from uuid import UUID


class DomainException(Exception):
    """Klasa bazowa (abstrakcyjna) - nie rzucamy jej bezpośrednio, tylko podklasy."""

    def __init__(self, code: str, message: str):
        if type(self) is DomainException:
            raise TypeError("DomainException jest abstrakcyjny - użyj konkretnego wyjątku.")
        super().__init__(message)
        self.code = code
        self.message = message


class DailySwipeLimitExceededException(DomainException):
    def __init__(self, limit: int):
        super().__init__(
            "recommendations.daily_swipe_limit_exceeded",
            f"Daily swipe limit ({limit}) has been reached. Try again tomorrow or buy Premium.",
        )
        self.limit = limit


class NothingToUndoException(DomainException):
    def __init__(self, reader_id: UUID):
        super().__init__(
            "recommendations.nothing_to_undo",
            f"Reader '{reader_id}' has no decision to undo.",
        )
        self.reader_id = reader_id


class BookRecentlyRejectedException(DomainException):
    def __init__(self, book_id: UUID, rejected_on: date, can_return_on: date):
        super().__init__(
            "recommendations.book_recently_rejected",
            f"Book '{book_id}' was rejected on {rejected_on}. It can return to the pool on {can_return_on}.",
        )
        self.book_id = book_id
        self.rejected_on = rejected_on
        self.can_return_on = can_return_on


class RecommendationPoolNotFoundException(DomainException):
    def __init__(self, pool_id: UUID):
        super().__init__(
            "recommendations.pool_not_found",
            f"Recommendation pool '{pool_id}' was not found.",
        )
        self.pool_id = pool_id
