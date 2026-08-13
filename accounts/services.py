from .models import Account, ResetPasswordToken, RegisterToken, PendingRegistration
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
from django.utils import timezone
import uuid

def authenticate_account(email, password): # Verifica se o usuário existe no banco
    account = authenticate(email=email, password=password) # Procura um usuário com mesmo password e email
    
    if not account: # Retorna None caso não exista  
        return None

    return account

def generate_auth_tokens(account): # Gera refresh_token e access_token para um usuário específico
    refresh = RefreshToken.for_user(account)

    return str(refresh.access_token), str(refresh)

def expire_reset_tokens(account): # Marca reset tokens expirados
    account.active_tokens.filter(expires_at__lte=timezone.now()).update(expired=True, active=False)

def count_account_active_reset_tokens(account): # Conta o número de reset tokens ativos
    tokens = account.active_tokens.filter(expired=False, active=True)

    return tokens.count()

def get_account_by_email(email): # Busca usuário no banco pelo email
    try:
        account = Account.objects.get(email=email)
    except Account.DoesNotExist:
        return None
    return account

def validate_reset_token(str_refresh_token): # Valida reset token
    try:
        key = uuid.UUID(str_refresh_token) # Verifica se o valor é um UUID válido
    except ValueError:
        return None
    
    try:
        reset_token = ResetPasswordToken.objects.get(key=key) # Busca um objeto ResetPasswordToken com a mesma key
    except ResetPasswordToken.DoesNotExist:
        return None
    
    if reset_token.expires_at < timezone.now(): # Verifica se o objeto está expirado
        return None
    
    if not reset_token.active: # Verifica se o token está ativo
        return None

    return reset_token

def deactivate_all_account_reset_tokens(account): # Desativa todos os reset tokens do usuário
    ResetPasswordToken.objects.filter(account=account, active=True).update(active=False)

def revoke_all_account_refresh_tokens(account): # Invalida todos os refresh tokens do usuário
    tokens = OutstandingToken.objects.filter(user=account) # Obtém todos os refresh tokens emitidos para o usuário
    
    for token in tokens:
        BlacklistedToken.objects.get_or_create(token=token) # Adiciona o token à blacklist

def create_register_token(account): # Cria token de registro para o usuário
    return RegisterToken.objects.create(account=account)

def count_active_register_tokens(pending_registration): # Conta quantos tokens de registro ativos tem um usuário
    return pending_registration.register_tokens.filter(active=True).count()

def get_and_validate_register_token(str_register_token):

    try:
        uuid_register_token = uuid.UUID(str_register_token) # Converte a chave recebida para UUID
    except ValueError:
        return None # Retorna None caso a chave não seja um UUID válido

    try:
        register_token = RegisterToken.objects.get(key=uuid_register_token) # Busca o token pelo UUID
    except RegisterToken.DoesNotExist:
        return None # Retorna None caso a chave não seja um UUID válido

    if not register_token.active or register_token.expired:
        return None

    return register_token

def clear_pending_registration_state(pending_registration): # Inativa o registro pendente e seus tokens de registro
    pending_registration.register_tokens.filter(active=True, expired=False).update(active=False)
    pending_registration.active = False 
    pending_registration.save() 

def get_pending_registration_by_email(email): # Pega ou cria um registro pendente ativo com o email informado
    registration, _ = PendingRegistration.objects.get_or_create(email=email, active=True)
    return registration 