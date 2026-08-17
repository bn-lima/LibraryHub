from django.db import models
from django.contrib.auth.models import AbstractUser
from .constants import AccountRole
import uuid
from datetime import timedelta
from django.utils import timezone

class Account(AbstractUser): # Modelo de usuário
    profile = models.ImageField(default="accounts/default.png")
    email = models.EmailField(max_length=250, unique=True)
    role = models.CharField(max_length=10, choices=AccountRole.choices(), default=AccountRole.CLIENT.value)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ["username"]
    
    def __str__(self):
        return f"{self.email} - {self.username}"
    
def get_token_expiration(): # Cria data de expiração para ResetPasswordToken
    return timezone.now() + timedelta(minutes=15)

class RegisterToken(models.Model): # Token para registrar usuário (será enviado por email)
    pending_registration = models.ForeignKey("PendingRegistration", on_delete=models.CASCADE, related_name="register_tokens")
    key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    expires_at = models.DateTimeField(default=get_token_expiration)
    expired = models.BooleanField(default=False)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.key} - {self.expires_at}"

class ResetPasswordToken(models.Model): # Modelo de token para reset de senha
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="active_tokens")
    key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(default=get_token_expiration)

    expired = models.BooleanField(default=False)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.account} - {self.key}"

def get_expiration_date():
    return timezone.now() + timedelta(days=7)

class PendingRegistration(models.Model): # Novo modelo de register token
    email = models.EmailField(max_length=250)
    created_at = models.DateTimeField(auto_now_add=True)
    expired = models.BooleanField(default=False)
    expires_at = models.DateTimeField(default=get_expiration_date)
    active = models.BooleanField(default=True)

    def is_expired(self):
        return self.expires_at < timezone.now()

    def mark_as_expired(self):
        self.expired = True
        self.active = False
        self.save(update_fields=["expired", "active"])

    def expire_register_tokens(self): # Invalida tokens de registro expirados
        return self.register_tokens.filter(
            expires_at__lte=timezone.now(),
            expired=False,
            active=True
        ).update(expired=True, active=False)

    def __str__(self):
        return f"{self.email} - {self.expires_at}"