from django.urls import path, include
from .views import AccountsListView, AccountDetailView, UpdateAccountView, RegistrationsRequestsListView, RegistrationRequestDetailView

urlpatterns = [
    path("accounts/", AccountsListView.as_view(), name="accounts"), # Mostra uma lista de contas

    path("account/", include([
        path("<int:pk>/", include([
            path("detail/", AccountDetailView.as_view(), name="detail"), # Mostra os detalhes de uma conta
            path("update/", UpdateAccountView.as_view(), name="update") # Atualiza os dados de uma conta
        ])),
    ])),   

    path("pending-registrations/", include([ # Mostra os registros pendentes
        path("", RegistrationsRequestsListView.as_view(), name="pending_registrations"),
        path("<int:pk>/detail/", RegistrationRequestDetailView.as_view(), name="detail")
    ])),
]