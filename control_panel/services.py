from accounts.models import Account
from loan.models import Loan, LoanReservation
from library.models import Book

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

def get_book_by_id(id):
    try:
        book = Book.objects.get(id=id)
    except Book.DoesNotExist:
        return None 
    return book

def get_loan_reservation_by_id(id): # Pega reserva pelo id
    try:
        reservation = LoanReservation.objects.get(id=id)
    except LoanReservation.DoesNotExist:
        return None
    return reservation