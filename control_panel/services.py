from accounts.models import Account

def get_account_by_id(id): # Busca uma conta com id específico
    try:
        account = Account.objects.get(id=id)
    except Account.DoesNotExist:
        return None
    return account
    