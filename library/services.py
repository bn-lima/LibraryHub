from .models import Book

def get_book_by_id(id):
    try:
        book = Book.objects.get(id=id)
    except Book.DoesNotExist:
        return None
    return book