from django.db import models
from accounts.models import Account
from library.models import Book
from django.utils import timezone
from datetime import timedelta

class Loan(models.Model): # Representa um empréstimo realizado por um usuário
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def remove_inactive_loan_items(self): # Verifica e remove itens inativos do loan
        removed_items, _ = self.items.filter(book__active=False).delete()

        return removed_items > 0

    def total_items(self): # Devolve a quantidade de livros no loan
        items_quantity = 0
        for item in self.items.all():
            items_quantity += item.quantity

        return items_quantity

    def __str__(self):
        return f"{self.account.email} - {self.created_at}"

class LoanItem(models.Model): # Representa um livro pertencente a um empréstimo específico
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name="items")
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

class LoanReservation(models.Model): # Representa os itens reservados
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE)
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="reservations")
    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField(blank=True, null=True)
    returned = models.BooleanField(default=False)
    returned_at = models.DateTimeField(blank=True, null=True)
    overdue = models.BooleanField(default=False)
    canceled = models.BooleanField(default=False)
    picked_up = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.account.username} - {self.due_date}"

    def mark_as_picked_up(self):
        self.picked_up = True
        self.save(update_fields=["picked_up"])

    def set_due_date(self):
        self.due_date = timezone.now() + timedelta(days=7)
        self.save(update_fields=["due_date"])

class ReservedItem(models.Model): # Representa os itens reservados
    reservation = models.ForeignKey(LoanReservation, on_delete=models.CASCADE, related_name="reserved_items")
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveBigIntegerField()