from django.urls import path, include
from .views import AddBookToLoanView, RemoveBookFromLoanView ,ReserveLoanView, CancelLoanReservationView

urlpatterns = [
    path("book/<int:pk>/", include([
        path("add/", AddBookToLoanView.as_view(), name="add"), # Adiciona um livro ao loan
        path("remove/", RemoveBookFromLoanView.as_view(), name="remove")
    ])),

    path("reserve/", ReserveLoanView.as_view(), name="reserve"),
    path("cancel/", CancelLoanReservationView.as_view(), name="cancel")
]