from django_filters import FilterSet, filters
from accounts.models import Account, PendingRegistration
from accounts.constants import AccountRole
from library.models import Book
from library.constants import BookCategory
from loan.models import Loan

class AccountsListFilter(FilterSet): # Filtro de contas

    role = filters.ChoiceFilter(choices=AccountRole.choices())

    class Meta:
        model = Account
        fields = ("role",)

class PendingRegistrationFilter(FilterSet):

    email = filters.CharFilter()
    created_at = filters.DateTimeFilter()
    expired = filters.BooleanFilter()
    expires_at = filters.DateTimeFilter()
    active = filters.BooleanFilter()

    class Meta:
        model = PendingRegistration
        fields = '__all__'

class BookListFilter(FilterSet): # Filtro de livros
    name = filters.CharFilter()
    category = filters.ChoiceFilter(choices=BookCategory.choices())
    synopsis = filters.CharFilter()
    quantity = filters.NumberFilter()
    author = filters.CharFilter()
    active = filters.BooleanFilter()
    created_at = filters.DateTimeFilter()
    updated_at = filters.DateTimeFilter()

    class Meta:
        model = Book
        fields = '__all__'

class LoanListFilter(FilterSet):
    account_email = filters.CharFilter(field_name="account__email")
    active = filters.BooleanFilter()
    created_at = filters.DateTimeFilter()

    class Meta:
        model = Loan
        fields = ("account__email", "active", "created_at")