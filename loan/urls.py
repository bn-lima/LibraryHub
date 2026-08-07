from django.urls import path, include
from .views import AddBookToLoanView, RemoveBookFromLoanView ,ReserveLoanView, CancelLoanReservationView, LoanDetailView, LoanReservationsView, LoanReservationDetailView

urlpatterns = [
    path("book/<int:pk>/", include([
        path("add/", AddBookToLoanView.as_view(), name="add"), # Adiciona um livro ao loan
        path("remove/", RemoveBookFromLoanView.as_view(), name="remove")
    ])),

    path("detail/", LoanDetailView.as_view(), name="detail"), # Mostra os detalhes de um loan
    path("reserve/", ReserveLoanView.as_view(), name="reserve"), # Reserva um loan
    path("cancel/", CancelLoanReservationView.as_view(), name="cancel"), # Cancela um loan

    path("reservations/", LoanReservationsView.as_view(), name="reservations"), # Mostra todas as reservas do usuário
    path("reservation/<int:pk>/detail/", LoanReservationDetailView.as_view(), name="reservation_detail") # Mostra os detalhes de uma reserva
]