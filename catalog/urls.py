from django.urls import path

from . import views

urlpatterns = [
    path("books/", views.BookListView.as_view()),
    path("books/<int:book_id>/", views.BookDetailView.as_view()),
]
