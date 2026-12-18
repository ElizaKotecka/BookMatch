"""Interfejs repozytorium, którego potrzebuje warstwa aplikacji.
W Pythonie zamiast interface z C# używamy typing.Protocol.
Implementacje są w warstwie prezentacji.
"""

from typing import Protocol
from uuid import UUID

from services.recommendations.domain.recommendation_pool import RecommendationPool


class RecommendationPoolRepository(Protocol):
    def get_by_id(self, pool_id: UUID) -> RecommendationPool | None: ...

    def save(self, pool: RecommendationPool) -> None: ...
