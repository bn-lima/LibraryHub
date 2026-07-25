from rest_framework import permissions
from rest_framework.generics import ListAPIView, RetrieveAPIView
from .serializers import BooksListSerializer, BookDetailSerializer
from .models import Book
from .pagination import BookListPagination
from .filters import BookListFilter
from django_filters.rest_framework import DjangoFilterBackend

class BooksListView(ListAPIView): # View responsável por listar todos os livros ativos
    serializer_class = BooksListSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Book.objects.filter(active=True)
    pagination_class = BookListPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = BookListFilter

class BookDetailView(RetrieveAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = BookDetailSerializer
    queryset = Book.objects.all()