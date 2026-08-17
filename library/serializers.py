from rest_framework import serializers
from .models import Book

class BooksListSerializer(serializers.ModelSerializer): # Serializer responsável por listar todos os livros ativos
    class Meta:
        model = Book
        fields = ("name", "category", "quantity")

class BookDetailSerializer(serializers.ModelSerializer): # Serializer responsável por listar todos os livros ativos
    class Meta:
        model = Book
        exclude = ("created_at", "updated_at")