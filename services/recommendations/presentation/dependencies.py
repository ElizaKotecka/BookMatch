"""Składanie zależności (odpowiednik rejestracji DI w Program.cs).
"""

from services.recommendations.application.services import RecommendationService

from .in_memory import InMemoryRecommendationPoolRepository

pool_repository = InMemoryRecommendationPoolRepository()


def get_recommendation_service() -> RecommendationService:
    return RecommendationService(pool_repository)
