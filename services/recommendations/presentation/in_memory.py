from uuid import UUID

from services.recommendations.domain.recommendation_pool import RecommendationPool


class InMemoryRecommendationPoolRepository:
    def __init__(self):
        self._pools: dict[UUID, RecommendationPool] = {}

    def get_by_id(self, pool_id: UUID) -> RecommendationPool | None:
        return self._pools.get(pool_id)

    def save(self, pool: RecommendationPool) -> None:
        self._pools[pool.id] = pool

