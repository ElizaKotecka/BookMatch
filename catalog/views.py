"""Kontroler Web API książek (odpowiednik `ProductController` z Lab 1).

GET    /api/books/        lista
POST   /api/books/        dodanie
GET    /api/books/{id}/   pojedyncza książka
PUT    /api/books/{id}/   aktualizacja
DELETE /api/books/{id}/   usunięcie (logiczne – flaga `deleted`)
"""

from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .repositories import book_repository
from .serializers import BookSerializer


def get_book_or_404(book_id: int):
    book = book_repository.get(book_id)
    if book is None:
        raise NotFound(f"Nie znaleziono książki o id {book_id}.")
    return book


@extend_schema(tags=["Books"])
class BookListView(APIView):
    @extend_schema(responses=BookSerializer(many=True))
    def get(self, request: Request) -> Response:
        books = book_repository.list()
        return Response(BookSerializer(books, many=True).data)

    @extend_schema(request=BookSerializer, responses={201: BookSerializer})
    def post(self, request: Request) -> Response:
        serializer = BookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        book = book_repository.add(settings.SYSTEM_USER_ID, **serializer.validated_data)
        return Response(BookSerializer(book).data, status=status.HTTP_201_CREATED)


@extend_schema(tags=["Books"])
class BookDetailView(APIView):
    @extend_schema(responses=BookSerializer)
    def get(self, request: Request, book_id: int) -> Response:
        book = get_book_or_404(book_id)
        return Response(BookSerializer(book).data)

    @extend_schema(request=BookSerializer, responses=BookSerializer)
    def put(self, request: Request, book_id: int) -> Response:
        get_book_or_404(book_id)
        serializer = BookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        book = book_repository.update(book_id, settings.SYSTEM_USER_ID, **serializer.validated_data)
        return Response(BookSerializer(book).data)

    @extend_schema(responses={204: None})
    def delete(self, request: Request, book_id: int) -> Response:
        get_book_or_404(book_id)
        book_repository.delete(book_id, settings.SYSTEM_USER_ID)
        return Response(status=status.HTTP_204_NO_CONTENT)
