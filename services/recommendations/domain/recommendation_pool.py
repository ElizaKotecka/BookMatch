"""Agregat RecommendationPool.
Pola są "prywatne", na zewnątrz wystawiamy tylko
@property bez settera, a kolekcje jako tuple (odpowiednik IReadOnlyCollection).
"""

from datetime import date, timedelta
from uuid import UUID, uuid4

from .exceptions import (
    BookRecentlyRejectedException,
    NothingToUndoException,
)
from .swipe_limit import SwipeLimitPolicy
from .value_objects import DailySwipeQuota, DecisionType, SwipeDecision

REJECTED_BOOK_COOLDOWN = timedelta(days=180)


class RecommendationPool:
    def __init__(self, reader_id: UUID):
        self._id = uuid4()
        self._reader_id = reader_id
        self._waiting_books: list[UUID] = []
        self._liked_books: list[UUID] = []
        self._rejected_on: dict[UUID, date] = {}
        self._last_decision: SwipeDecision | None = None
        self._quota: DailySwipeQuota | None = None

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def reader_id(self) -> UUID:
        return self._reader_id

    @property
    def waiting_books(self) -> tuple[UUID, ...]:
        return tuple(self._waiting_books)

    @property
    def liked_books(self) -> tuple[UUID, ...]:
        return tuple(self._liked_books)

    @property
    def can_undo(self) -> bool:
        return self._last_decision is not None

    def prepare_recommendations(self, book_ids: list[UUID], today: date) -> None:
        for book_id in book_ids:
            rejected_on = self._rejected_on.get(book_id)
            if rejected_on is not None:
                can_return_on = rejected_on + REJECTED_BOOK_COOLDOWN
                if today < can_return_on:
                    raise BookRecentlyRejectedException(book_id, rejected_on, can_return_on)

            if book_id not in self._waiting_books:
                self._waiting_books.append(book_id)

    def like_book(self, book_id: UUID, limit_policy: SwipeLimitPolicy, today: date) -> None:
        self._make_decision(book_id, DecisionType.LIKE, limit_policy, today)
        self._liked_books.append(book_id)

    def reject_book(self, book_id: UUID, limit_policy: SwipeLimitPolicy, today: date) -> None:
        self._make_decision(book_id, DecisionType.REJECT, limit_policy, today)
        self._rejected_on[book_id] = today

    def undo_last_decision(self) -> None:
        if self._last_decision is None:
            raise NothingToUndoException(self._reader_id)

        decision = self._last_decision
        if decision.type == DecisionType.LIKE:
            self._liked_books.remove(decision.book_id)
        else:
            del self._rejected_on[decision.book_id]

        # książka wraca na początek puli, żeby czytelnik od razu ją zobaczył
        self._waiting_books.insert(0, decision.book_id)
        # cofnąć można tylko ostatnią decyzję, więc drugie cofnięcie już nie przejdzie
        self._last_decision = None
        # uwaga: cofnięcie nie oddaje wykorzystanej decyzji z dziennego limitu

    def _make_decision(
        self, book_id: UUID, decision_type: DecisionType, limit_policy: SwipeLimitPolicy, today: date
    ) -> None:
        if book_id not in self._waiting_books:
            raise ValueError(f"Book {book_id} is not in the recommendation pool")

        # najpierw limit - jeśli rzuci wyjątek, stan puli się nie zmienia
        self._count_decision(limit_policy, today)

        self._waiting_books.remove(book_id)
        self._last_decision = SwipeDecision(book_id=book_id, type=decision_type)

    def _count_decision(self, limit_policy: SwipeLimitPolicy, today: date) -> None:
        limit = limit_policy.daily_limit()
        if limit is None:
            return  # Premium - limit nie jest sprawdzany

        # nowy dzień = licznik od zera
        if self._quota is not None and self._quota.day == today:
            used = self._quota.used
        else:
            used = 0
        quota = DailySwipeQuota(day=today, used=used, limit=limit)
        self._quota = quota.register_decision()
