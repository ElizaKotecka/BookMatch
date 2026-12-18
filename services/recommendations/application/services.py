"""Usługa aplikacyjna kontekstu Przeglądanie i rekomendacje.
Każda komenda wygląda tak samo:
pobierz pulę z repozytorium -> wywołaj metodę agregatu -> zapisz -> zwróć DTO.
Reguły biznesowe są w agregacie.
"""

from datetime import date
from typing import Protocol
from uuid import UUID

from services.recommendations.domain.exceptions import RecommendationPoolNotFoundException
from services.recommendations.domain.recommendation_pool import RecommendationPool
from services.recommendations.domain.swipe_limit import FreeReaderLimit, PremiumNoLimit, SwipeLimitPolicy

from .dtos import RecommendationPoolDto
from .repositories import RecommendationPoolRepository


class RecommendationServiceInterface(Protocol):
    """Interfejs usługi"""

    def create_pool(self, reader_id: UUID) -> RecommendationPoolDto: ...
    def get_pool(self, pool_id: UUID) -> RecommendationPoolDto: ...
    def prepare_recommendations(self, pool_id: UUID, book_ids: list[UUID]) -> RecommendationPoolDto: ...
    def like_book(self, pool_id: UUID, book_id: UUID, is_premium: bool = False) -> RecommendationPoolDto: ...
    def reject_book(self, pool_id: UUID, book_id: UUID, is_premium: bool = False) -> RecommendationPoolDto: ...
    def undo_last_decision(self, pool_id: UUID) -> RecommendationPoolDto: ...


class RecommendationService:
    # zależności wstrzykiwane przez konstruktor
    def __init__(self, repository: RecommendationPoolRepository):
        self._repository = repository

    def create_pool(self, reader_id: UUID) -> RecommendationPoolDto:
        pool = RecommendationPool(reader_id=reader_id)
        self._repository.save(pool)
        return self._to_dto(pool)

    def get_pool(self, pool_id: UUID) -> RecommendationPoolDto:
        pool = self._get_existing_pool(pool_id)
        return self._to_dto(pool)

    def prepare_recommendations(self, pool_id: UUID, book_ids: list[UUID]) -> RecommendationPoolDto:
        pool = self._get_existing_pool(pool_id)
        pool.prepare_recommendations(book_ids, date.today())
        self._repository.save(pool)
        return self._to_dto(pool)

    def like_book(self, pool_id: UUID, book_id: UUID, is_premium: bool = False) -> RecommendationPoolDto:
        pool = self._get_existing_pool(pool_id)
        pool.like_book(book_id, self._limit_policy(is_premium), date.today())
        self._repository.save(pool)
        return self._to_dto(pool)

    def reject_book(self, pool_id: UUID, book_id: UUID, is_premium: bool = False) -> RecommendationPoolDto:
        pool = self._get_existing_pool(pool_id)
        pool.reject_book(book_id, self._limit_policy(is_premium), date.today())
        self._repository.save(pool)
        return self._to_dto(pool)

    def undo_last_decision(self, pool_id: UUID) -> RecommendationPoolDto:
        pool = self._get_existing_pool(pool_id)
        pool.undo_last_decision()
        self._repository.save(pool)
        return self._to_dto(pool)

    def _get_existing_pool(self, pool_id: UUID) -> RecommendationPool:
        pool = self._repository.get_by_id(pool_id)
        if pool is None:
            raise RecommendationPoolNotFoundException(pool_id)
        return pool

    def _limit_policy(self, is_premium: bool) -> SwipeLimitPolicy:
        # na razie informację o Premium dostajemy w żądaniu
        if is_premium:
            return PremiumNoLimit()
        return FreeReaderLimit()

    def _to_dto(self, pool: RecommendationPool) -> RecommendationPoolDto:
        return RecommendationPoolDto(
            pool_id=pool.id,
            reader_id=pool.reader_id,
            waiting_book_ids=pool.waiting_books,
            liked_book_ids=pool.liked_books,
            can_undo=pool.can_undo,
        )
