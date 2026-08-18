from django.urls import path, include
from .views import AccountsListView, AccountDetailView, UpdateAccountView, RegistrationsRequestsListView, RegistrationRequestDetailView, BooksListView, BookDetailView, RegisterBookView, UpdateBookView, LoanListView

urlpatterns = [
    path("accounts/", AccountsListView.as_view(), name="accounts"), # Mostra uma lista de contas

    path("account/", include([
        path("<int:pk>/", include([
            path("detail/", AccountDetailView.as_view(), name="detail"), # Mostra os detalhes de uma conta
            path("update/", UpdateAccountView.as_view(), name="update") # Atualiza os dados de uma conta
        ])),
    ])),   

    path("request-registration/", include([ # Mostra os registros pendentes
        path("list/", RegistrationsRequestsListView.as_view(), name="list"), # Lista as requisições de registro
        path("<int:pk>/detail/", RegistrationRequestDetailView.as_view(), name="detail") # Mostra os detalhes de uma requisção de registro
    ])),

    path("book/", include([
        path("list/", BooksListView.as_view(), name="list"), # Lista os livros
        path("register/", RegisterBookView.as_view(), name="register"), # Registra um livro no sistema

        path("<int:pk>/", include([
            path("detail/", BookDetailView.as_view(), name="detail"), # Mostra os detalhes de um livro
            path("update/", UpdateBookView.as_view(), name="update") # Atualiza os dados de um livro
        ])),
    ])),

    path("loan/", include([
        path("list/", LoanListView.as_view(), name="list")
    ]))
]