from rest_framework import serializers
from .models import Account, ResetPasswordToken, RegisterToken
from .validators import PASSWORD_VALIDATOR, USERNAME_VALIDATOR
from .services import authenticate_account, generate_auth_tokens, expire_reset_tokens, count_account_active_reset_tokens, get_account_by_email, validate_reset_token, deactivate_all_account_reset_tokens, revoke_all_account_refresh_tokens, create_register_token, count_active_register_tokens, get_and_validate_register_token, clear_pending_registration_state, get_pending_registration_by_email
from .email import send_password_reset_email, send_email_confirmation
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

class RequestAccountRegistrationSerializer(serializers.Serializer):  # Valida os dados necessários para solicitar o registro de uma conta
    email = serializers.EmailField(max_length=250, required=True)

    def validate(self, data):
        email = data.get("email")

        if get_account_by_email(email): # Impede o registro caso o email já pertença a uma conta
            raise serializers.ValidationError("An account with this email already exists")

        pending_registration = get_pending_registration_by_email(email) # Obtém ou cria o registro pendente associado ao email

        pending_registration.expire_register_tokens() # Invalida tokens de registro expirados

        if count_active_register_tokens(pending_registration) >= 3: # Limita a quantidade de tokens ativos
            raise serializers.ValidationError("Too many registration tokens. Try again later")

        data["pending_registration"] = pending_registration  # Adiciona o registro pendente aos dados validados

        return data

    def save(self, **kwargs):

        pending_registration = self.validated_data.get("pending_registration")  # Obtém o registro pendente validado

        register_token = RegisterToken.objects.create( # Cria um token de registro relacionado ao registro pendente
            pending_registration=pending_registration,
        )

        send_email_confirmation( # Envia o email de confirmação
            pending_registration.email,
            register_token.key,
        )

        return pending_registration, register_token

class ConfirmAccountActivationSerializer(serializers.Serializer): # Serializer responsável por ativar a conta do usuário
    profile = serializers.ImageField(required=False)
    username = serializers.CharField(max_length=150, required=True, validators=[USERNAME_VALIDATOR])
    password = serializers.CharField(max_length=128, write_only=True, required=True, validators=[PASSWORD_VALIDATOR])
    confirm_password = serializers.CharField(max_length=128, write_only=True, required=True, validators=[PASSWORD_VALIDATOR])

    def validate(self, data):

        str_register_token = self.context.get("register_token") # Pega a string de register token passado no context

        register_token = get_and_validate_register_token(str_register_token) # Valida a string de register token e retorna o objeto do banco

        if not register_token: # Retorna erro caso register token seja inválido
            raise serializers.ValidationError("Invalid register_token")

        pending_registration = register_token.pending_registration # Pega o registro relacionado ao token

        if pending_registration.is_expired(): # Verifica se o registro está expirado
            pending_registration.mark_as_expired()
            raise serializers.ValidationError("Registration has expired")

        if not pending_registration.active: # Verifica se o registro está inativo
            raise serializers.ValidationError("Registration is not active")

        if data.get("password") != data.get("confirm_password"): # Verifica se as senhas são iguais
            raise serializers.ValidationError("Passwords do not match")

        if Account.objects.filter(username=data.get("username")).exists(): # Verifica se existe uma conta com o username informado
            raise serializers.ValidationError("An account with this username already exists")

        data["register_token"] = register_token # Adiciona register_token nos dados validados
        return data

    def save(self, **kwargs):
        register_token = self.validated_data.pop("register_token")
        pending_registration = register_token.pending_registration # Pega a registro associado ao register token

        password = self.validated_data.pop("password")
        self.validated_data.pop("confirm_password")


        account = Account.objects.create(**self.validated_data)  # Cria conta

        account.set_password(password) # Define senha da conta
        account.email = pending_registration.email # Define email da conta
        account.save()

        clear_pending_registration_state(pending_registration) # Finaliza o registro pendente após a ativação da conta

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
        str_reset_token = self.context.get("reset_token")

        reset_token = validate_reset_token(str_reset_token) # Valida str_reset_token

        if not reset_token:
            raise serializers.ValidationError("Invalid reset token")
        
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