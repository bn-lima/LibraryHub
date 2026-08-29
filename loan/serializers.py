from rest_framework import serializers
from .services import get_loan_by_account, has_reached_loan_limit, add_book_to_loan, is_book_in_loan, remove_loan_item_from_loan, reserve_items, restore_reserved_items_to_stock
from .models import Loan, LoanItem, LoanReservation, ReservedItem

class LoanItemsSerializer(serializers.ModelSerializer): # Mostra os itens de um determinado loan
    book_name = serializers.SerializerMethodField()
    # ADICIONAR CAMPO DE IMAGEM
    class Meta:
        model = LoanItem
        exclude = ("loan",)

    def get_book_name(self, obj):
        return str(obj.book.name)

class LoanDetailSerializer(serializers.ModelSerializer): # Mostra os detalhes de um loan
    items = LoanItemsSerializer(many=True)

    class Meta:
        model = Loan
        exclude = ("account", "active")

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

class RemoveBookFromLoanSerializer(serializers.Serializer): # Serializer responsável por remover livros do loan

    def validate(self, data):
        loan = self.context.get("loan")
        book = self.context.get("book")

        loan_item = is_book_in_loan(book, loan) # Verifica se o livro está no loan

        if not loan_item: # Retorna erro caso não exista esse livro no loan
            raise serializers.ValidationError("This book is not in your loan")

        data["loan_item"] = loan_item
        return data

    def save(self, **kwargs):
        quantity = self.context.get("quantity")
        loan_item = self.validated_data.get("loan_item")
        loan = self.context.get("loan")

        if loan.remove_inactive_loan_items(): # Remove os livos inativos do loan
            raise serializers.ValidationError("Inactive books have been removed from the loan")

        return remove_loan_item_from_loan(loan_item, quantity)

class ReserveLoanSerializer(serializers.Serializer): # Serializer responsável por reservar um loan

    def validate(self, data):
        account = self.context.get("account")

        if account.reservations.filter(returned=False, canceled=False).exists():
            raise serializers.ValidationError("You already have an active reservation")

        return data
    
    def create(self, validated_data):
        account = self.context.get("account")
        loan = self.context.get("loan")

        success = loan_reservation = reserve_items(loan, account)

        if not success:
            raise serializers.ValidationError(loan_reservation)

        return loan_reservation

class CancelLoanReservationSerializer(serializers.Serializer): # Serializer responsável por cancelar uma reserva e devolver os itens para o estoque

    def save(self, **kwargs):
        loan_reservation = self.context.get("loan_reservation")
        
        restore_reserved_items_to_stock(loan_reservation)
        loan_reservation.canceled = True
        loan_reservation.save()

        return loan_reservation

class LoanReservationsSerializer(serializers.ModelSerializer): # Mostra TODOS os loans do usuário
    reservation_id = serializers.SerializerMethodField()

    class Meta:
        model = LoanReservation
        fields = ("reservation_id", "created_at", "due_date",)

    def get_reservation_id(self, obj):
        return int(obj.id)

class ReservedItemsSerializer(serializers.ModelSerializer): # Mostra os itens de um loan específico

    class Meta:
        model = ReservedItem
        exclude = ("reservation",)

class LoanReservationDetailSerializer(serializers.ModelSerializer): # Mostra os detalhes de um loan específico
    reserved_items = ReservedItemsSerializer(many=True) # Itens do loan

    class Meta:
        model = LoanReservation
        fields = [
    "created_at",
    "due_date",
    "returned",
    "returned_at",
    "overdue",
    "canceled",
    "picked_up",
    "reserved_items"
]