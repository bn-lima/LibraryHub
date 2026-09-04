from django.urls import path, include
from .views import AccountsListView, AccountDetailView, UpdateAccountView, RegistrationsRequestsListView, RegistrationRequestDetailView, BooksListView, BookDetailView, RegisterBookView, UpdateBookView, LoanListView, LoanDetailView, LoanToggleStatusView, AddNewItemToLoanView, DeleteItemFromLoanView, CreateAccountLoanView, AccountLoansListView, CreateAccountLoanReservationView, MarkReservationAsPickedUpView, LoanReservationsListView, LoanReservationDetailView, MarkReservationAsReturnedView, ExtendLoanReservationDueDateView, CancelAccountReservationView

urlpatterns = [
    path("account/", include([

        path("list/", AccountsListView.as_view(), name="accounts"),

        path("<int:pk>/", include([
            path("detail/", AccountDetailView.as_view(), name="account_detail"), # Mostra os detalhes de uma conta
            path("update/", UpdateAccountView.as_view(), name="account_update") # Atualiza os dados de uma conta
        ])),
    ])),   

    path("request-registration/", include([ # Mostra os registros pendentes
        path("list/", RegistrationsRequestsListView.as_view(), name="list"), # Lista as requisições de registro
        path("<int:pk>/detail/", RegistrationRequestDetailView.as_view(), name="request_registration_detail") # Mostra os detalhes de uma requisção de registro
    ])),

    path("book/", include([
        path("list/", BooksListView.as_view(), name="list"), # Lista os livros
        path("register/", RegisterBookView.as_view(), name="register"), # Registra um livro no sistema

        path("<int:pk>/", include([
            path("detail/", BookDetailView.as_view(), name="book_detail"), # Mostra os detalhes de um livro
            path("update/", UpdateBookView.as_view(), name="book_update") # Atualiza os dados de um livro
        ])),
    ])),

    path("loan/", include([
        path("list/", LoanListView.as_view(), name="loan_list"), # Mostra uma lista de loans

        path("account/<int:pk>/", include([
            path("create/", CreateAccountLoanView.as_view(), name="create_account_loan"), # Pega ou cria um loan para uma conta
            path("list/", AccountLoansListView.as_view(), name="list"), # Lista os loans de uma conta específica

            path("account-loan/<int:loan_id>/", include([
                path("reservation/", CreateAccountLoanReservationView.as_view(), name="create_account_reservation")
            ]))
        ])),

        path("<int:pk>/", include([
            path("detail/", LoanDetailView.as_view(), name="loan_detail"), # Mostra os detalhes de um loan
            path("toggle-status/", LoanToggleStatusView.as_view(), name="toggle-status"), # Atualiza o status do loan

            path("book/<int:book_id>/", include([
                path("add/", AddNewItemToLoanView.as_view(), name="add_book_to_loan"), # Adiciona livro ao loan
                path("remove/", DeleteItemFromLoanView.as_view(), name="remove_book_to_loan") # Remove livro ao loan
            ])),
        ])),

        path("loan-reservation/", include([
            path("list/", LoanReservationsListView.as_view(), name= "list"),

            path("<int:pk>/", include([
                path("detail/", LoanReservationDetailView.as_view(), name="detail"), # Mostra os detalhes de uma reserva
                path("pickup/", MarkReservationAsPickedUpView.as_view(), name="pickup"), # Marca a reserva como retirada
                path("return/", MarkReservationAsReturnedView.as_view(), name="return_loan_reservation"), # Retorna uma reserva
                path("extend/", ExtendLoanReservationDueDateView.as_view(), name="extend"), # Define um prazo de devolução personalizado
                path("cancel/", CancelAccountReservationView.as_view(), name="cancel_account_loan_reservation")
            ])),
        ])),
    ])),
]