from django_filters import FilterSet, filters
from accounts.models import Account, PendingRegistration
from accounts.constants import AccountRole

class AccountsListFilter(FilterSet):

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