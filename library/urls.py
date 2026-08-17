from django.urls import path
from .views import BooksListView, BookDetailView

urlpatterns = [
    path("books/", BooksListView.as_view(), name="books"), # Lista todos os livros disponíveis
    path("book/<int:pk>/detail/", BookDetailView.as_view(), name="detail")
]