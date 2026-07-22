from rest_framework.views import APIView
from rest_framework import status, permissions
from rest_framework.generics import ListAPIView
from .serializers import BooksListSerializer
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