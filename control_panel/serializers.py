from rest_framework import serializers
from accounts.models import Account, PendingRegistration
from accounts.validators import USERNAME_VALIDATOR, PASSWORD_VALIDATOR
from accounts.services import revoke_all_account_refresh_tokens
from library.models import Book
from loan.models import Loan, LoanItem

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
        fields = ("book_id", "name", "category", "quantity", "active")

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

    class Meta:
        model = Loan
        fields = '__all__'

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

    class Meta:
        model = Loan
        fields = ("active", "created_at", "items")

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