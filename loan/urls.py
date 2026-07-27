from django.urls import path, include
from .views import AddBookToLoanView, RemoveBookFromLoanView

urlpatterns = [
    path("", include([
        path("book/<int:pk>/", include([
            path("add/", AddBookToLoanView.as_view(), name="add"), # Adiciona um livro ao loan
            path("remove/", RemoveBookFromLoanView.as_view(), name="remove")
        ]))
    ])),
]