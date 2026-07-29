from django.urls import path, include
from .views import AddBookToLoanView, RemoveBookFromLoanView ,ReserveLoanView

urlpatterns = [
    path("book/<int:pk>/", include([
        path("add/", AddBookToLoanView.as_view(), name="add"), # Adiciona um livro ao loan
        path("remove/", RemoveBookFromLoanView.as_view(), name="remove")
    ])),

    path("reserve/", ReserveLoanView.as_view(), name="reserve")
]