from django.db import models
from django.contrib.auth.models import AbstractUser
from .constants import AccountRole

class Account(AbstractUser):
    email = models.EmailField(max_length=250, unique=True)
    role = models.CharField(max_length=10, choices=AccountRole.choices(), default=AccountRole.CLIENT.value)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return f"{self.email} - {self.username}"