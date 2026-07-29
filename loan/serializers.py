from rest_framework import serializers
from .services import get_loan_by_account, has_reached_loan_limit, add_book_to_loan, is_book_in_loan, remove_loan_item_from_loan, reserve_items
from .models import LoanReservation

class QuantitySerializer(serializers.Serializer): # Valida quantidade
    quantity = serializers.IntegerField(default=1)

    def validate(self, data):

        if data.get("quantity") <= 0: # Retorna erro caso a quantidade seja 0 ou menor
            raise serializers.ValidationError("Invalid quantity")

        return data

class AddBookToLoanSerializer(serializers.Serializer): # Adiciona o livro no loan

    def save(self, **kwargs):
        book = self.context.get("book")
        account = self.context.get("account")
        quantity = self.context.get("quantity")

        loan = get_loan_by_account(account) # Pega o loan do usuário logado

        if loan.remove_inactive_loan_items(): # Remove os livos inativos do loan
            raise serializers.ValidationError("Inactive books have been removed from the loan")

        if not book.active: # Retorna erro caso o livro esteja inativo
            raise serializers.ValidationError("This book is inactive")

        if has_reached_loan_limit(loan): # Verifica se o limite de livros do loan foi atingido (3 livros por loan)
            raise serializers.ValidationError("Loan limit reached")

        loan_item = add_book_to_loan(book, quantity, loan) # Adiciona o livro ao loan

        if not loan_item: # Retorna erro caso não haja cópias suficientes disponíveis
            raise serializers.ValidationError("Not enough copies available")
        
        return loan_item

class RemoveBookFromLoanSerializer(serializers.Serializer):

    def validate(self, data):
        loan = self.context.get("loan")
        book = self.context.get("book")

        loan_item = is_book_in_loan(book, loan)

        if not loan_item:
            raise serializers.ValidationError("This book is not in your loan")

        data["loan_item"] = loan_item
        return data

    def save(self, **kwargs):
        quantity = self.context.get("quantity")
        loan_item = self.validated_data.get("loan_item")
        loan = self.context.get("loan")
        book = self.context.get("book")

        if loan.remove_inactive_loan_items(): # Remove os livos inativos do loan
            raise serializers.ValidationError("Inactive books have been removed from the loan")

        return remove_loan_item_from_loan(loan_item, quantity)

class ReserveLoanSerializer(serializers.Serializer):

    def validate(self, data):
        account = self.context.get("account")

        if account.reservations.filter(returned=False).exists():
            raise serializers.ValidationError("You already have an active reservation")

        return data
    
    def create(self, validated_data):
        account = self.context.get("account")
        loan = self.context.get("loan")

        loan_reservation = reserve_items(loan, account)

        return loan_reservation