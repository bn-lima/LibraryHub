from django.contrib import admin
from .models import Book

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "synopsis", "author", "quantity", "created_at", "updated_at", "active")
    search_list = ("name", "category", "synopsis", "author", "quantity", "created_at", "updated_at", "active")