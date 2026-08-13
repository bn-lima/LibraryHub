from django.core.management import BaseCommand
from accounts.models import PendingRegistration
from django.utils import timezone

class Command(BaseCommand):
    help = "Desativa registros expirados"

    def handle(self, *args, **options):
        PendingRegistration.objects.filter(
            expired=False,
            active=True,
            expires_at__lte=timezone.now()
        ).update(
            expired=True,
            active=False
        )