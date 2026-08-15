from django.urls import path, include
from .views import AccountsListView, AccountDetailView, UpdateAccountView

urlpatterns = [
    path("accounts/", AccountsListView.as_view(), name="accounts"), # Mostra uma lista de contas

    path("account/", include([
        path("<int:pk>/", include([
            path("detail/", AccountDetailView.as_view(), name="detail"), # Mostra os detalhes de uma conta
            path("update/", UpdateAccountView.as_view(), name="update") # Atualiza os dados de uma conta
        ])),

    ])) # Mostra os detalhes de uma conta   
]