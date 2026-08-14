from django.urls import path
from .views import AccountsListView, AccountDetailView

urlpatterns = [
    path("accounts/", AccountsListView.as_view(), name="accounts"), # Mostra uma lista de contas
    path("account/<int:pk>/detail/", AccountDetailView.as_view(), name="detail") # Mostra os detalhes de uma conta
]