from .models import Book
import django_filters

class BookListFilter(django_filters.FilterSet): # Classe de filtro para Book List View
    name = django_filters.CharFilter(lookup_expr="icontains")
    category = django_filters.CharFilter(lookup_expr="icontains")
    author = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Book
        fields = ("name", "category", "author")