from django.core.management.base import BaseCommand
from accounts.models import RegisterToken
from django.utils import timezone

class Command(BaseCommand):

    help = "Expira e desativa register_tokens expirados"

    def handle(self, *args, **options):
        RegisterToken.objects.filter(
            expired=False,
            active=True,
            expires_at__lte=timezone.now()
        ).update(
            active=False,
            expired=True
        )