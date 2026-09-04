from rest_framework import serializers
from .models import Book

class BooksListSerializer(serializers.ModelSerializer): # Serializer responsável por listar todos os livros ativos
    book_id = serializers.SerializerMethodField()
    
    class Meta:
        model = Book
        fields = ("book_cover", "book_id", "name", "category", "quantity")

    def get_book_id(self, obj):
        return int(obj.id)

class BookDetailSerializer(serializers.ModelSerializer): # Serializer responsável por listar todos os livros ativos
    class Meta:
        model = Book
        exclude = ("created_at", "updated_at")