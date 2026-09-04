from rest_framework import serializers
from accounts.models import Account, PendingRegistration
from accounts.validators import USERNAME_VALIDATOR, PASSWORD_VALIDATOR
from accounts.services import revoke_all_account_refresh_tokens
from library.models import Book
from loan.models import Loan, LoanItem, LoanReservation, ReservedItem
from loan.services import add_book_to_loan, remove_loan_item_from_loan, reserve_items, restore_reserved_items_to_stock
from django.utils import timezone
from datetime import timedelta

class AccountsListSerializer(serializers.ModelSerializer): # Mostra uma lista de contas
    account_id = serializers.SerializerMethodField()
    
    class Meta:
        model = Account
        fields = ("email", "role", "account_id")

    def get_account_id(self, obj):
        return int(obj.id)

class AccountDetailSerializer(serializers.ModelSerializer): # Mostra os detalhes de uma conta
    account_id = serializers.SerializerMethodField()

    class Meta:
        model = Account
        fields = ("profile", "email", "username", "role", "account_id")

    def get_account_id(self, obj):
        return int(obj.id)

class UpdateAccountSerializer(serializers.ModelSerializer): # View responsável por atualizar dados de uma conta
    confirmation_password = serializers.CharField(max_length=128, required=True, write_only=True)

    class Meta:
        model = Account
        fields = ("confirmation_password", "username", "email", "role", "password", "profile")

        extra_kwargs = { # Define os atributos dos campos
            "username": {
                "required":False,
                "validators": [USERNAME_VALIDATOR]
            },
            "email": {
                "required":False
            },
            "password": {
                "required":False,
                "validators": [PASSWORD_VALIDATOR]
            }
        }

    def validate(self, data):
        authenticated_account = self.context.get("authenticated_account")
        # # Verifica se a senha de confirmação está correta
        if  not authenticated_account.check_password(data.get("confirmation_password")):
            raise serializers.ValidationError("Invalid confirmation_password")
        # Verifica se já existe uma conta com o username informado
        if Account.objects.filter(username=data.get("username")).exists():
            raise serializers.ValidationError("An account with this username already exists")

        return data

    def save(self, **kwargs):
        self.validated_data.pop("confirmation_password")
        password = self.validated_data.pop("password", None) # Remove password dos dados validados

        if password:
            self.instance.set_password(password) # Define nova senha
            revoke_all_account_refresh_tokens(self.instance) # Invalida todos os refresh_tokens da conta

        return super().save(**kwargs)

class RegistrationsRequestsSerializer(serializers.ModelSerializer): # Serializa objetos de PendingRegistration
    registration_id = serializers.SerializerMethodField()

    class Meta:
        model = PendingRegistration
        fields = "__all__"

    def get_registration_id(self, obj):
        return int(obj.id)

#Book
class BooksListSerializer(serializers.ModelSerializer): # Lista os livros
    book_id = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = ("book_cover", "book_id", "name", "category", "quantity", "active")

    def get_book_id(self, obj):
        return int(obj.id)

class BookDetailSerializer(serializers.ModelSerializer): # Mostra os detalhes de um livro
    book_id = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = '__all__'

    def get_book_id(self, obj):
        return int(obj.id)

class BookSerializer(serializers.ModelSerializer): # Registra e Atualiza dados de um livro

    class Meta:
        model = Book
        fields = '__all__'

# Loan

class LoanListSerializer(serializers.ModelSerializer): # Mostra uma lista de loans
    account_email = serializers.SerializerMethodField()
    total_items = serializers.SerializerMethodField()

    class Meta:
        model = Loan
        fields = '__all__'

    def get_total_items(self, obj):
        return int(obj.total_items())

    def get_account_email(self, obj):
        return str(obj.account.email)

class LoanItemsSerializer(serializers.ModelSerializer): # Mostra todos os itens de determinado loan
    book_name = serializers.SerializerMethodField()
    is_book_active = serializers.SerializerMethodField()

    class Meta:
        model = LoanItem
        exclude = ("loan",)

    def get_book_name(self, obj):
        return str(obj.book.name)

    def get_is_book_active(self, obj):
        return bool(obj.book.active)
    
class LoanDetailSerializer(serializers.ModelSerializer): # Mostra os detalhes de um loan
    items = LoanItemsSerializer(many=True) # Lista os itens do loan
    total_items = serializers.SerializerMethodField()
    loan_id = serializers.SerializerMethodField()
    owner_id = serializers.SerializerMethodField()
    owner_email = serializers.SerializerMethodField()

    class Meta:
        model = Loan
        fields = ("loan_id", "active", "created_at", "owner_id", "owner_email", "total_items", "items")

    def get_loan_id(self, obj):
        return int(obj.id)

    def get_owner_id(self, obj):
        return int(obj.account.id)

    def get_owner_email(self, obj):
        return str(obj.account.email)

    def get_total_items(self, obj):
        return int(obj.total_items())

class LoanToggleStatusSerializer(serializers.Serializer): # Atualiza o status do loan
    active = serializers.BooleanField(required=True) # Recebe o novo status que será aplicado ao loan

    def validate(self, data):
        loan = self.context.get("loan") # Recupera o empréstimo enviado pelo contexto da view

        if loan.active and data.get("active") == True: # Verifica se o empréstimo já está ativo e o usuário tentou ativá-lo novamente
            raise serializers.ValidationError("This loan is already active")

        if not loan.active and data.get("active") == False: # Verifica se o empréstimo já está inativo e o usuário tentou desativá-lo novamente
            raise serializers.ValidationError("This loan is already deactivated")

        if data.get("active") and Loan.objects.filter(account=loan.account, active=True).exclude(pk=loan.pk).exists(): # Verifica se o usuário já possui outro empréstimo ativo
            raise serializers.ValidationError("This user already has an active loan")

        data["loan"] = loan
        return data

    def save(self, **kwargs):
        loan = self.validated_data.get("loan")

        loan.active = self.validated_data.get("active") # Atualiza o status do empréstimo com o novo valor recebido
        loan.save()
        return loan

class AddNewItemToLoanSerializer(serializers.Serializer): # Adiciona book no loan
    quantity = serializers.IntegerField(default=1)

    def validate(self, data):
        book = self.context.get("book")
        loan = self.context.get("loan")

        if data.get("quantity") <= 0: # Verifica se a quantidade é válida 
            raise serializers.ValidationError("Invalid quantity")

        if loan.remove_inactive_loan_items(): # Remove os livos inativos do loan
            raise serializers.ValidationError("Inactive books have been removed from the loan")
        
        if not book.active: # Verifica se o livro está ativo
            raise serializers.ValidationError("This book is not active")

        data["loan"] = loan
        data["book"] = book
        return data

    def create(self, validated_data):
        quantity = validated_data.get("quantity")
        book = validated_data.get("book")
        loan = validated_data.get("loan")

        loan_item = add_book_to_loan(book, quantity, loan) # Adiciona o livro ao loan

        if not loan_item: # Retorna erro caso não haja cópias suficientes disponíveis
            raise serializers.ValidationError("Not enough copies available")

        return loan_item

class DeleteItemFromLoanSerializer(serializers.Serializer): # Remove livros do loan
    quantity = serializers.IntegerField(default=1)

    def validate(self, data):
        loan = self.context.get("loan")
        book = self.context.get("book")
        quantity = data.get("quantity")

        if quantity <=0: # Valida quantidade 
            raise serializers.ValidationError("Invalid quantity")

        loan_item = LoanItem.objects.filter(loan=loan, book=book).first() # Verifica se o livro existe no loan

        if not loan_item: # Retorna erro caso não exista
            raise serializers.ValidationError("This book does not exist in your loan")

        if not book.active: # Verifica se o livro está ativo
            loan_item.delete()
            raise serializers.ValidationError("The inactive book was completely removed from the loan")

        data["loan_item"] = loan_item
        data["quantity"] = quantity
        return data

    def save(self, **kwargs):
        loan_item = self.validated_data.get("loan_item")
        quantity = self.validated_data.get("quantity")

        return remove_loan_item_from_loan(loan_item, quantity) # Remove a quantidade de livros do loan

class CreateAccountLoanSerializer(serializers.Serializer): # Cria ou pega um loan existente de determinada conta

    def validate(self, data):
        account = self.context.get("account")

        loan, created = Loan.objects.get_or_create(account=account, active=True)

        data["is_loan_newly_created"] = created
        data["loan"] = loan
        return data

    def save(self, **kwargs):
        is_loan_newly_created = self.validated_data.get("is_loan_newly_created")
        loan = self.validated_data.get("loan")

        return loan, is_loan_newly_created

class CreateAccountLoanReservationSerializer(serializers.Serializer): # Cria uma reserva de loan para o usuário

    def validate(self, data):
        account = self.context.get("account")

        if account.reservations.filter(returned=False, canceled=False).exists(): # Verifica se o usuário tem uma reserva de loan ativa
            raise serializers.ValidationError("This user already has an active reservation")

        loan = self.context.get("loan") # Pega conta passada no context

        if loan.account != account: # Retorna erro caso o usuário não seja o dono do loan
            raise serializers.ValidationError("This user is not the loan owner")

        if not loan.active: # Retorna erro caso o loan não esteja ativo
            raise serializers.ValidationError("This loan is not active")
        
        return data

    def create(self, validated_data):
        account = self.context.get("account")
        loan = self.context.get("loan")

        success, loan_reservation = reserve_items(loan, account) # Reserva itens do loan

        if not success: # Retorna erro caso não tenha estoque suficiente
            raise serializers.ValidationError(loan_reservation)

        return loan_reservation

class LoanReservationDetailSerializer(serializers.ModelSerializer):
    loan = LoanDetailSerializer()

    class Meta:
        model = LoanReservation
        fields = '__all__'

    def get_loan_id(self, obj):
        return int(obj.id)

class LoanReservationsListSerializer(serializers.ModelSerializer): # Lista as reservas

    class Meta:
        model = LoanReservation
        fields = '__all__'

class LoanReservedItemsSerializer(serializers.ModelSerializer): # Mostra os itens de uma reserva
    book_name = serializers.SerializerMethodField()
    
    class Meta:
        model = ReservedItem
        exclude = ("reservation",)

    def get_book_name(self, obj):
        return str(obj.book.name)

class LoanReservationDetailSerializer(serializers.ModelSerializer): # Mostra os detalhes de uma reserva
    reserved_items = LoanReservedItemsSerializer(many=True)
    total_items = serializers.SerializerMethodField() # Total de itens da reserva

    class Meta:
        model = LoanReservation
        fields = (
    "loan",
    "account",
    "created_at",
    "due_date",
    "returned",
    "returned_at",
    "overdue",
    "canceled",
    "picked_up",
    "total_items",
    "reserved_items"
)   

    def get_total_items(self, obj):
        return int(obj.loan.total_items())

class MarkReservationAsPickedUpSerializer(serializers.Serializer): # Marca a reserva como retirada

    def validate(self, data):
        loan_reservation = self.context.get("loan_reservation")
        
        if loan_reservation.picked_up: # Verifica se a reserva já foi retirada
            raise serializers.ValidationError("This loan reservation was already picked up")

        if loan_reservation.returned: # Verifica se a reserva retornou
            raise serializers.ValidationError("This loan_reservation was already returned")

        if loan_reservation.canceled: # Verifica se a reserva está cancelada
            raise serializers.ValidationError("This loan_reservation is canceled")

        data["loan_reservation"] = loan_reservation
        return data

    def save(self, **kwargs):
        loan_reservation = self.validated_data.get("loan_reservation")

        loan_reservation.mark_as_picked_up() # Marca como retirado
        loan_reservation.set_due_date() # Seta prazo de devolução 

        return loan_reservation

class MarkReservationAsReturnedSerializer(serializers.Serializer): # Marca uma reserva como retornada

    def validate(self, data):
        loan_reservation = self.context.get("loan_reservation")

        if loan_reservation.returned: # Verifica se a reserva já foi retornada
            raise serializers.ValidationError("This reservation was already returned")

        if loan_reservation.canceled: # Verifica se a reserva está cancelada
            raise serializers.ValidationError("This reservation is canceled")

        if not loan_reservation.picked_up:
            raise serializers.ValidationError("The items were not picked up")

        if loan_reservation.due_date < timezone.now(): # Verifica se a reserva está atrasada
            loan_reservation.overdue = True # Marca como atrasada
            loan_reservation.save()

        data["loan_reservation"] = loan_reservation
        return data

    def save(self, **kwargs):
        loan_reservation = self.validated_data.get("loan_reservation")
        # Marca a reserva como retornada e define a data de retorno
        loan_reservation.returned = True
        loan_reservation.returned_at = timezone.now()
        loan_reservation.save()

        restore_reserved_items_to_stock(loan_reservation)

        return loan_reservation

class ExtendLoanReservationDueDateSerializer(serializers.ModelSerializer): # Define um prazo de devolução personalizado
    new_due_date = serializers.DateTimeField(required=True)
    confirmation_password = serializers.CharField(max_length=128, required=True, write_only=True)

    class Meta:
        model = LoanReservation
        fields = ("new_due_date", "confirmation_password")

    def validate(self, data):
        new_due_date = data.get("new_due_date")
        loan_reservation = self.instance
        authenticated_account = self.context.get("authenticated_account")

        if not authenticated_account.check_password(data.get("confirmation_password")): # Verifica se a senha de confirmação está correta
            raise serializers.ValidationError("Invalid confirmation_password")

        if new_due_date < timezone.now(): # Verifica se o novo prazo é inferior ao dia de hoje
            raise serializers.ValidationError("The due date cannot be in the past")

        if new_due_date > (timezone.now() + timedelta(days=30)): # Verifica se o novo prazo é maior que 30 dias
            raise serializers.ValidationError("The due date cannot exceed 30 days from today")

        if loan_reservation.canceled: # Verifica se a reserva está cancelada
            raise serializers.ValidationError("This reservation is canceled")

        if loan_reservation.returned: # Verifica se a reserva já foi retornada
            raise serializers.ValidationError("This reservation was already returned")

        if loan_reservation.overdue: # Verifica se a reserva está marcada como atrasada
            raise serializers.ValidationError("This reservation is overdue")
        
        elif loan_reservation.due_date < timezone.now(): # Verifica se a reserva está atrasada
            loan_reservation.overdue = True # Marca a reserva como atrasada
            loan_reservation.save()
            raise serializers.ValidationError("This reservation is overdue")

        data["loan_reservation"] = loan_reservation    
        return data

    def save(self, **kwargs):
        loan_reservation = self.validated_data.get("loan_reservation")

        loan_reservation.due_date = self.validated_data.get("new_due_date") # Define e salva o novo prazo
        loan_reservation.save()

        return loan_reservation
    
class CancelAccountReservationSerializer(serializers.Serializer): # Cancela uma reserva
    confirmation_password = serializers.CharField(max_length=128, required=True, write_only=True)

    def validate(self, data):
        authenticated_account = self.context.get("authenticated_account")

        if not authenticated_account.check_password(data.get("confirmation_password")):
            raise serializers.ValidationError("Invalid confirmation_password")

        loan_reservation = self.context.get("loan_reservation")

        if loan_reservation.returned: # Verifica se a reserva já foi retornada
            raise serializers.ValidationError("This reservation had already been returned")

        if loan_reservation.picked_up: # Verifica se a reserva já foi retirada
            raise serializers.ValidationError("You cannot cancel a reservation that has already been picked up")

        if loan_reservation.canceled: # Verifica se a reserva está cancelada
            raise serializers.ValidationError("This reservation is canceled")

        if loan_reservation.overdue:
            raise serializers.ValidationError("This reservation is overdue")
        
        if loan_reservation.due_date < timezone.now():
            loan_reservation.overdue = True
            loan_reservation.save()
            raise serializers.ValidationError("This reservation is overdue")

        data["loan_reservation"] = loan_reservation # Adiciona a reserva nos dados validados
        return data

    def save(self, **kwargs):
        loan_reservation = self.validated_data.get("loan_reservation")

        loan_reservation.canceled = True # Cancela e salva a reserva
        loan_reservation.save(update_fields=["canceled"])

        restore_reserved_items_to_stock(loan_reservation) # Devolve os livros da reserva para o estoque

        return loan_reservation