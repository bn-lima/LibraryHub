from django_filters import FilterSet, filters
from accounts.models import Account
from accounts.constants import AccountRole

class AccountsListFilter(FilterSet):

    role = filters.ChoiceFilter(choices=AccountRole.choices())

    class Meta:
        model = Account
        fields = ("role",)