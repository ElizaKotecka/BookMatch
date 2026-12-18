"""Kontroler HTTP puli propozycji - woła usługę i tłumaczy wyjątki domenowe na kody HTTP."""

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from services.recommendations.domain.exceptions import DomainException, RecommendationPoolNotFoundException

from .dependencies import get_recommendation_service
from .serializers import (
    BookRequestSerializer,
    CreatePoolRequestSerializer,
    PrepareRecommendationsRequestSerializer,
    RecommendationPoolSerializer,
)


class RecommendationApiView(APIView):
    serializer_class = RecommendationPoolSerializer  # żeby Swagger nie zgłaszał błędów

    def handle_exception(self, exc):
        if isinstance(exc, RecommendationPoolNotFoundException):
            return Response({"code": exc.code, "message": exc.message}, status=status.HTTP_404_NOT_FOUND)
        if isinstance(exc, DomainException):
            # dane są poprawne, ale stan puli nie pozwala na operację
            return Response({"code": exc.code, "message": exc.message}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        if isinstance(exc, ValueError):
            return Response(
                {"code": "validation.invalid_argument", "message": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().handle_exception(exc)

    def pool_response(self, dto, status_code=status.HTTP_200_OK) -> Response:
        # zmienia DTO na JSON
        return Response(RecommendationPoolSerializer(dto).data, status=status_code)

    def read_decision(self, request: Request):
        serializer = BookRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data["book_id"], serializer.validated_data["is_premium"]


class RecommendationPoolListView(RecommendationApiView):
    def post(self, request: Request) -> Response:
        serializer = CreatePoolRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dto = get_recommendation_service().create_pool(serializer.validated_data["reader_id"])
        return self.pool_response(dto, status.HTTP_201_CREATED)


class RecommendationPoolDetailView(RecommendationApiView):
    def get(self, request: Request, pool_id) -> Response:
        dto = get_recommendation_service().get_pool(pool_id)
        return self.pool_response(dto)


class PrepareRecommendationsView(RecommendationApiView):
    def post(self, request: Request, pool_id) -> Response:
        serializer = PrepareRecommendationsRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dto = get_recommendation_service().prepare_recommendations(pool_id, serializer.validated_data["book_ids"])
        return self.pool_response(dto)


class LikesView(RecommendationApiView):
    def post(self, request: Request, pool_id) -> Response:
        book_id, is_premium = self.read_decision(request)
        dto = get_recommendation_service().like_book(pool_id, book_id, is_premium)
        return self.pool_response(dto)


class RejectionsView(RecommendationApiView):
    def post(self, request: Request, pool_id) -> Response:
        book_id, is_premium = self.read_decision(request)
        dto = get_recommendation_service().reject_book(pool_id, book_id, is_premium)
        return self.pool_response(dto)


class UndoView(RecommendationApiView):
    def post(self, request: Request, pool_id) -> Response:
        dto = get_recommendation_service().undo_last_decision(pool_id)
        return self.pool_response(dto)
