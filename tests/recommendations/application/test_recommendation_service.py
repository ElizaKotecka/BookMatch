"""Testy RecommendationService - współpraca usługi z repozytorium.
Sprawdzamy, czy usługa pobiera pulę, wywołuje komendę i zapisuje (albo NIE zapisuje przy błędzie).
"""

from datetime import date
from unittest.mock import Mock
from uuid import uuid4

import pytest

from services.recommendations.application.repositories import RecommendationPoolRepository
from services.recommendations.application.services import RecommendationService
from services.recommendations.domain.exceptions import RecommendationPoolNotFoundException
from services.recommendations.domain.recommendation_pool import RecommendationPool

READER_ID = uuid4()


@pytest.fixture
def repository():
    return Mock(spec=RecommendationPoolRepository)


@pytest.fixture
def service(repository):
    return RecommendationService(repository)


def test_create_pool_for_reader_saves_new_pool(service, repository):
    # Act
    result = service.create_pool(READER_ID)

    # Assert
    repository.save.assert_called_once()
    assert result.reader_id == READER_ID


def test_get_pool_when_pool_exists_returns_pool_dto(service, repository):
    # Arrange
    pool = RecommendationPool(reader_id=READER_ID)
    repository.get_by_id.return_value = pool

    # Act
    result = service.get_pool(pool.id)

    # Assert
    assert result.pool_id == pool.id
    repository.get_by_id.assert_called_once_with(pool.id)


def test_like_book_when_pool_exists_saves_pool_with_liked_book(service, repository):
    # Arrange
    pool = RecommendationPool(reader_id=READER_ID)
    book_id = uuid4()
    pool.prepare_recommendations([book_id], date.today())
    repository.get_by_id.return_value = pool

    # Act
    result = service.like_book(pool.id, book_id)

    # Assert
    repository.save.assert_called_once_with(pool)
    assert result.liked_book_ids == (book_id,)


def test_like_book_when_pool_does_not_exist_throws_not_found_and_never_saves(service, repository):
    # Arrange
    repository.get_by_id.return_value = None
    pool_id = uuid4()

    # Act
    with pytest.raises(RecommendationPoolNotFoundException) as exc_info:
        service.like_book(pool_id, uuid4())

    # Assert
    assert exc_info.value.pool_id == pool_id
    repository.save.assert_not_called()
