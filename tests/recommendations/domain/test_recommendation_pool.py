"""Testy agregatu RecommendationPool (Pula propozycji).

Niezmienniki z docs/architecture/stateDiagram-subscription.md:
1. czytelnik bez Premium nie podejmie więcej decyzji niż dzienny limit,
2. można cofnąć tylko ostatnią decyzję,
3. odrzucona książka nie wraca do puli przez 6 miesięcy.
"""

from datetime import date, timedelta
from uuid import uuid4

import pytest

from services.recommendations.domain.exceptions import (
    BookRecentlyRejectedException,
    DailySwipeLimitExceededException,
    NothingToUndoException,
)
from services.recommendations.domain.recommendation_pool import RecommendationPool
from services.recommendations.domain.swipe_limit import FreeReaderLimit

TODAY = date(2027, 1, 10)
READER_ID = uuid4()


def pool_with_books(count):
    pool = RecommendationPool(reader_id=READER_ID)
    book_ids = []
    for _ in range(count):
        book_ids.append(uuid4())
    pool.prepare_recommendations(book_ids, TODAY)
    return pool, book_ids


def test_like_book_when_book_in_pool_moves_book_to_liked():
    # Arrange
    pool, (first, second) = pool_with_books(2)

    # Act
    pool.like_book(first, FreeReaderLimit(), TODAY)

    # Assert
    assert pool.liked_books == (first,)
    assert pool.waiting_books == (second,)


def test_like_book_when_free_reader_over_daily_limit_throws_and_keeps_book_in_pool():
    # Arrange
    pool, books = pool_with_books(3)
    limit = FreeReaderLimit(limit=2)
    pool.like_book(books[0], limit, TODAY)
    pool.reject_book(books[1], limit, TODAY)

    # Act
    with pytest.raises(DailySwipeLimitExceededException) as exc_info:
        pool.like_book(books[2], limit, TODAY)

    # Assert
    assert exc_info.value.limit == 2
    assert pool.waiting_books == (books[2],)


def test_undo_last_decision_when_no_decisions_throws_nothing_to_undo():
    # Arrange
    pool = RecommendationPool(reader_id=READER_ID)

    # Act
    with pytest.raises(NothingToUndoException) as exc_info:
        pool.undo_last_decision()

    # Assert
    assert exc_info.value.reader_id == READER_ID


def test_prepare_recommendations_when_book_rejected_less_than_6_months_ago_throws_book_recently_rejected():
    # Arrange
    pool, (book_id,) = pool_with_books(1)
    pool.reject_book(book_id, FreeReaderLimit(), TODAY)

    # Act
    with pytest.raises(BookRecentlyRejectedException) as exc_info:
        pool.prepare_recommendations([book_id], TODAY + timedelta(days=30))

    # Assert
    assert exc_info.value.book_id == book_id
    assert exc_info.value.can_return_on == TODAY + timedelta(days=180)
