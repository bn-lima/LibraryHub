from rest_framework import serializers
from .models import Account, ResetPasswordToken
from .validators import PASSWORD_VALIDATOR
from .services import authenticate_account, generate_auth_tokens, expire_reset_tokens, count_account_active_reset_tokens, get_account_by_email, validate_reset_token, deactivate_all_account_reset_tokens, revoke_all_account_refresh_tokens
from .email import send_password_reset_email
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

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
    
class PasswordResetRequestSerializer(serializers.Serializer): # Serializer responsável por criar um reset password token
    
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

        email = send_password_reset_email(account.email, reset_token.key)

        return reset_token.key, email.message()
    
class RefreshAccessTokenSerializer(serializers.Serializer): # Valida e retorna novo token de acesso
    refresh_token = serializers.CharField(required=True)

    def validate(self, data):
        try:
            refresh = RefreshToken(data.get("refresh_token")) # Valida o refresh token
        except TokenError:
            raise serializers.ValidationError({"refresh_token": "invalid or expired refresh token"})
        
        new_access_token = str(refresh.access_token)
        data["new_access_token"] = new_access_token # Adiciona new_access_token nos dados validados

        return data
    
    def save(self, **kwargs):
        return self.validated_data.get("new_access_token") # Retorna o novo token de acesso
    
class ForgotPasswordRequestSerializer(serializers.Serializer): # Serializer responsável por criar um reset password token para usuários não logados
    email = serializers.EmailField(required=True, max_length=250)

    def validate(self, data):

        account = get_account_by_email(data.get("email")) # Busca account pelo email

        if not account: # Retorna erro caso não exista
            raise serializers.ValidationError("An account with this email does not exist")
        
        expire_reset_tokens(account) # Marca reset tokens expirados
        if count_account_active_reset_tokens(account) >= 3: # Retorna erro se o usuário tiver 3 ou mais reset tokens ativos
            raise serializers.ValidationError("Too many password reset requests. Please wait 15 minutes before trying again")

        data["account"] = account # Adiciona account nos dados validados
        return data
    
    def save(self, **kwargs):
        account = self.validated_data.get("account") # Pega account dos dados validados

        reset_token = ResetPasswordToken.objects.create(account=account) # Cria reset_token para o usuário
        print("="*100)
        print(reset_token.key, flush=True)
        print("="*100)
        email = send_password_reset_email(account.email, reset_token.key)

        return reset_token.key, email.message()
    
class ResetPasswordSerializer(serializers.Serializer): # Serializer responsável por validar reset token e trocar senha do usuário
    new_password = serializers.CharField(required=True, max_length=128, validators=[PASSWORD_VALIDATOR])
    confirm_new_password = serializers.CharField(required=True, max_length=128, validators=[PASSWORD_VALIDATOR])

    def validate(self, data):
        str_reset_token = self.context.get("str_reset_token")

        reset_token = validate_reset_token(str_reset_token) # Valida str_reset_token

        if not reset_token:
            raise serializers.ValidationError("Invalid or expired reset token")
        
        if data.get("new_password") != data.get("confirm_new_password"): # Verifica se a nova senha e confirmar senha são iguais
            raise serializers.ValidationError("Passwords do not match")
        
        account = reset_token.account # Pega account dono do reset token

        if account.check_password(data.get("new_password")): # Verifica se a nova senha é igual a senha atual
            raise serializers.ValidationError("The new password cannot be the same as your current password")
        
        data["account"] = account # Adiciona account nos dados validados
        return data
    
    def save(self, **kwargs):
        account = self.validated_data.get("account")

        account.set_password(self.validated_data.get("new_password")) # Define a nova senha de forma segura
        account.save()

        revoke_all_account_refresh_tokens(account) # Invalida todos os refresh tokens do usuário
        deactivate_all_account_reset_tokens(account) # Desativa todos os reset tokens do usuário

        return account