from rest_framework import serializers
from .models import Account, ResetPasswordToken
from .validators import PASSWORD_VALIDATOR
from .services import authenticate_account, generate_auth_tokens, expire_reset_tokens, count_account_active_reset_tokens
from .email import send_password_reset_email

class RegisterSerializer(serializers.ModelSerializer): # Serializer responsável por registrar um usuário
    confirm_password = serializers.CharField(max_length=128, required=True)

    class Meta:
        model = Account
        fields = ["username", "email", "password", "confirm_password"]

        extra_kwargs = { # Adiciona parâmetros extras nos campos password e confirm_password
            "confirm_password": {"validators": [PASSWORD_VALIDATOR], "write_only": True},
            "password": {"validators": [PASSWORD_VALIDATOR], "write_only": True}
        }

    def validate(self, data):

        if data["password"] != data["confirm_password"]: # Verifica se a senha e confirmar senha são iguais
            raise serializers.ValidationError("Passwords do not match")
        
        return data
    
    def create(self, validated_data):
        # Remove password e confirm_password dos dados validados
        password = validated_data.pop("password")
        validated_data.pop("confirm_password")

        account = Account.objects.create(**validated_data) # Cria uma instância de Account
        account.set_password(password) # Define password de forma segura na instância
        account.save()

        return account
    
class LoginSerializer(serializers.Serializer): # Serializer responsável por logar um usuário
    email = serializers.EmailField(max_length=250, required=True)
    password = serializers.CharField(max_length=128, required=True)

    def validate(self, data):

        account = authenticate_account(data.get("email"), data.get("password")) # Verifica se existe um usuário com essas credenciais no banco

        if not account:
            raise serializers.ValidationError("Invalid credentials")
        
        access_token, refresh_token = generate_auth_tokens(account) # Cria refresh token e access token para o usuário

        # Adiciona refresh_token e access_token nos dados validados
        data["refresh_token"] = refresh_token
        data["access_token"] = access_token

        return data
    
    def save(self, **kwargs):
        return self.validated_data.get("access_token"), self.validated_data.get("refresh_token") # Retorna refresh_token e access_token
    
class RequestPasswordResetSerializer(serializers.Serializer): # Serializer responsável por criar um reset password token
    
    def validate(self, data):
        account = self.context.get("account")

        expire_reset_tokens(account)
        active_tokens = count_account_active_reset_tokens(account)
        if active_tokens >= 3: # Verica se o usuário tem 3 ou mais tokens criados
            raise serializers.ValidationError("Too many password reset requests. Please wait 15 minutes before trying again.")
        
        return data
    
    def create(self, validated_data):
        account = self.context.get("account")

        reset_token = ResetPasswordToken.objects.create(account=account) # Cria um reset password token para o usuário 

        send_password_reset_email(account.email, reset_token.key)

        return reset_token