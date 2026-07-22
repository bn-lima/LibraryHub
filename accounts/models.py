from django.db import models
from django.contrib.auth.models import AbstractUser
from .constants import AccountRole
import uuid
from datetime import timedelta
from django.utils import timezone

class Account(AbstractUser): # Modelo de usuário
    email = models.EmailField(max_length=250, unique=True)
    role = models.CharField(max_length=10, choices=AccountRole.choices(), default=AccountRole.CLIENT.value)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return f"{self.email} - {self.username}"
    
def get_token_expiration(): # Cria data de expiração para ResetPasswordToken
    return timezone.now() + timedelta(minutes=15)

class ResetPasswordToken(models.Model): # Modelo de token para reset de senha
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="active_tokens")
    key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(default=get_token_expiration)

    expired = models.BooleanField(default=False)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.account} - {self.key}"