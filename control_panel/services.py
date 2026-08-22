from accounts.models import Account
from loan.models import Loan

def get_account_by_id(id): # Busca uma conta com id específico
    try:
        account = Account.objects.get(id=id)
    except Account.DoesNotExist:
        return None
    return account

def get_loan_by_id(id): # Pega loan por id
    try:
        loan = Loan.objects.get(id=id)
    except Loan.DoesNotExist:
        return None
    return loan