from django_filters import FilterSet, filters
from accounts.models import Account, PendingRegistration
from accounts.constants import AccountRole
from library.models import Book
from library.constants import BookCategory
from loan.models import Loan, LoanReservation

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
        exclude = ("book_cover",)

class LoanListFilter(FilterSet): # Filtro de loans
    account_email = filters.CharFilter(field_name="account__email")
    active = filters.BooleanFilter()
    created_at = filters.DateTimeFilter()

    class Meta:
        model = Loan
        fields = ("account__email", "active", "created_at")

class LoanReservationsListFilter(FilterSet): # Filtro de reservas

    loan = filters.NumberFilter()
    account_email = filters.CharFilter(field_name="account__email")
    account_username = filters.CharFilter(field_name="account__username")
    created_at = filters.DateTimeFilter()
    due_date = filters.DateTimeFilter()
    returned = filters.BooleanFilter()
    returned_at = filters.DateTimeFilter()
    overdue = filters.BooleanFilter()
    canceled = filters.BooleanFilter()
    picked_up = filters.BooleanFilter()

    class Meta:
        model = LoanReservation
        fields = '__all__'