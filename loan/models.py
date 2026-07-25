from django.db import models
from accounts.models import Account
from library.models import Book

class Loan(models.Model): # Representa um empréstimo realizado por um usuário
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)

    def remove_inactive_loan_items(self): # Verifica e remove itens inativos do loan
        removed_items, _ = self.items.filter(book__active=False).delete()

        return removed_items > 0

    def __str__(self):
        return f"{self.account.email} - {self.created_at}"

class LoanItem(models.Model): # Representa um livro pertencente a um empréstimo específico
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name="items")
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
