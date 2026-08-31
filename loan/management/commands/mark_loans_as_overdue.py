from django.core.management.base import BaseCommand
from loan.models import LoanReservation
from django.utils import timezone

class Command(BaseCommand):
    help = "Marca loans atrasados como overdue"

    def handle(self, *args, **options):
        LoanReservation.objects.filter(due_date__lte=timezone.now(), overdue=False, returned=False, canceled=False).update(overdue=True)