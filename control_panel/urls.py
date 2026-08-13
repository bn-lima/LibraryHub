from django.urls import path
from .views import AccountsListView

urlpatterns = [
    path("accounts/", AccountsListView.as_view(), name="accounts")
]