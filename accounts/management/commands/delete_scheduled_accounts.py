from django.core.management.base import BaseCommand
from accounts.models import Account
from django.utils import timezone

class Command(BaseCommand):
    help = "Deleta contas que estão desativadas por muito tempo"

    def handle(self, *args, **options):
        Account.objects.filter(
            scheduled_deletion_at__lte=timezone.now(),
            active=False
        ).delete()