from django.db import models
from .constants import BookCategory

class Book(models.Model): # Modelo de livro
    name = models.CharField(max_length=250)
    book_cover = models.ImageField(default="books/default.png")
    category = models.CharField(max_length=20, choices=BookCategory.choices())
    synopsis = models.TextField()
    quantity = models.PositiveIntegerField()
    author = models.CharField(max_length=200)

    active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.quantity}"