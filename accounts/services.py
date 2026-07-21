from .models import Account
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone

def authenticate_account(email, password): # Verifica se o usuário existe no banco
    account = authenticate(email=email, password=password) # Procura um usuário com mesmo password e email
    
    if not account: # Retorna None caso não exista  
        return None

    return account

def generate_auth_tokens(account): # Gera refresh_token e access_token para um usuário específico
    refresh = RefreshToken.for_user(account)

    return str(refresh.access_token), str(refresh)

def expire_reset_tokens(account): # Marca reset tokens expirados
    account.active_tokens.filter(expires_at__lte=timezone.now()).update(expired=True)

def count_account_active_reset_tokens(account): # Conta o número de reset tokens ativos
    tokens = account.active_tokens.filter(expired=False)

    return tokens.count()

def get_account_by_email(email): # Busca usuário no banco pelo email
    try:
        account = Account.objects.get(email=email)
    except Account.DoesNotExist:
        return None
    return account