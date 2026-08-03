from django.urls import path, include
from .views import AddBookToLoanView, RemoveBookFromLoanView ,ReserveLoanView, CancelLoanReservationView, LoanDetailView, LoanReservationsView, LoanReservationDetailView

urlpatterns = [
    path("book/<int:pk>/", include([
        path("add/", AddBookToLoanView.as_view(), name="add"), # Adiciona um livro ao loan
        path("remove/", RemoveBookFromLoanView.as_view(), name="remove")
    ])),

    path("detail/", LoanDetailView.as_view(), name="detail"),
    path("reserve/", ReserveLoanView.as_view(), name="reserve"),
    path("cancel/", CancelLoanReservationView.as_view(), name="cancel"),

    path("reservations/", LoanReservationsView.as_view(), name="reservations"),
    path("reservation/<int:pk>/detail/", LoanReservationDetailView.as_view(), name="reservation_detail")
]