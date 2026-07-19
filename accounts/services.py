from .models import Account
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

def authenticate_account(email, password): # Verifica se o usuário existe no banco

    account = authenticate(email=email, password=password) # Procura um usuário com mesmo password e email
    
    if not account: # Retorna None caso não exista
        return None

    return account

def generate_auth_tokens(account): # Gera refresh_token e access_token para um usuário específico

    refresh = RefreshToken.for_user(account)

    return str(refresh.access_token), str(refresh)