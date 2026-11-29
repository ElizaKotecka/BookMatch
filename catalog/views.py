"""Kontrolery Web API (odpowiednik `ProductController` z Lab 1).

Każdy ViewSet udostępnia CRUD:
    GET    /api/<zasób>/        lista
    GET    /api/<zasób>/{id}/   pojedynczy rekord
    POST   /api/<zasób>/        dodanie
    PUT    /api/<zasób>/{id}/   aktualizacja
    DELETE /api/<zasób>/{id}/   usunięcie (logiczne – flaga `deleted`)
"""

from django.conf import settings
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.exceptions import NotFound
from rest_framework.request import Request
from rest_framework.response import Response

from .repositories import InMemoryRepository, book_repository, tag_repository
from .serializers import BookSerializer, TagSerializer

_ID_PARAMETER = OpenApiParameter("id", OpenApiTypes.INT, OpenApiParameter.PATH)


@extend_schema_view(
    retrieve=extend_schema(parameters=[_ID_PARAMETER]),
    update=extend_schema(parameters=[_ID_PARAMETER]),
    destroy=extend_schema(parameters=[_ID_PARAMETER]),
)
class InMemoryCrudViewSet(viewsets.GenericViewSet):
    """Wspólna logika CRUD; podklasy wskazują repozytorium i serializer."""

    repository: InMemoryRepository  # ustawiane w podklasach
    lookup_value_regex = r"\d+"  # w adresie /{id}/ akceptujemy tylko cyfry

    def _get_or_404(self, pk: str):
        entity = self.repository.get(int(pk))
        if entity is None:
            raise NotFound(f"Nie znaleziono rekordu o id {pk}.")
        return entity

    def list(self, request: Request) -> Response:
        serializer = self.get_serializer(self.repository.list(), many=True)
        return Response(serializer.data)

    def retrieve(self, request: Request, pk: str) -> Response:
        return Response(self.get_serializer(self._get_or_404(pk)).data)

    def create(self, request: Request) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        entity = self.repository.add(settings.SYSTEM_USER_ID, **serializer.validated_data)
        return Response(self.get_serializer(entity).data, status=status.HTTP_201_CREATED)

    def update(self, request: Request, pk: str) -> Response:
        self._get_or_404(pk)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        entity = self.repository.update(int(pk), settings.SYSTEM_USER_ID, **serializer.validated_data)
        return Response(self.get_serializer(entity).data)

    def destroy(self, request: Request, pk: str) -> Response:
        self._get_or_404(pk)
        self.repository.delete(int(pk), settings.SYSTEM_USER_ID)
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(tags=["Books"])
class BookViewSet(InMemoryCrudViewSet):
    serializer_class = BookSerializer
    repository = book_repository


@extend_schema(tags=["Tags"])
class TagViewSet(InMemoryCrudViewSet):
    serializer_class = TagSerializer
    repository = tag_repository
