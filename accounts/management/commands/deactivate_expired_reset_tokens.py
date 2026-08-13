from django.core.management.base import BaseCommand
from accounts.models import ResetPasswordToken
from django.utils import timezone

class Command(BaseCommand):
    help = "Desativa todos os reset tokens expirados"

    def handle(self, *args, **options):
        ResetPasswordToken.objects.filter(
            active=True,
            expired=False,
            expires_at__lte=timezone.now()
        ).update(
            active=False,
            expired=True
        )