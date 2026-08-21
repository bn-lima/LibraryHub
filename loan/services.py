from .models import Loan, LoanItem, ReservedItem, LoanReservation
from django.db import transaction

def get_loan_by_account(account):
    loan, _ = Loan.objects.get_or_create(account=account)
    return loan

def is_book_in_loan(book, loan):

    loan_item = LoanItem.objects.filter(book=book, loan=loan).first()

    if not loan_item:
        return False
    return loan_item

def add_book_to_loan(book, quantity, loan): # Adiciona o livro no loan

    loan_item = is_book_in_loan(book, loan) # Verifica se o livro já existe no loan

    if not loan_item:
        if quantity > book.quantity: # Verifica se há quantidade suficiente 
            return None

        return LoanItem.objects.create(loan=loan, book=book, quantity=quantity) # Cria um novo item no loan

    total_quantity = loan_item.quantity + quantity # Soma a quantidade atual com a solicitada

    if total_quantity > book.quantity:# Verifica se a quantidade total não excede as cópias do livro disponíveis
        return None

    loan_item.quantity = total_quantity # Atualiza a quantidade do livro no empréstimo
    loan_item.save()
    return loan_item

def has_reached_loan_limit(loan, quantity): # Retorna verdadeiro se o loan atingir o limite de 3 itens
    items_quantity = quantity # Armazena a quantidade total de livros no loan

    if loan.items.exists():
        for item in loan.items.all(): # Percorre todos os itens do loan
            items_quantity += item.quantity # Soma a quantidade de cada livro

            if items_quantity > 3: # Verifica se o limite de livros foi atingido
                return True
    else:
        if quantity > 3:
            return True

    return False # Retorna falso caso o limite não tenha sido atingido

def remove_loan_item_from_loan(loan_item, quantity): # Remove itens do loan
    new_quantity = loan_item.quantity - quantity

    if new_quantity <=0:
        loan_item.delete()
        return None

    loan_item.quantity = new_quantity
    loan_item.save(update_fields=["quantity"]) # Atualiza APENAS o campo quantity do modelo
    return loan_item

def create_loan_reservation(loan, account):
    return LoanReservation.objects.create(account=account, loan=loan)

@transaction.atomic
def reserve_items(loan, account):
    loan_reservation = create_loan_reservation(loan, account)

    items = loan.items.select_for_update()   

    for item in items:

        if item.quantity > item.book.quantity:
            raise Exception({"detail": "Insufficient stock", "book_name": item.book.name})
            
        ReservedItem.objects.create(
            reservation = loan_reservation,
            book = item.book,
            quantity = item.quantity
        )

        book = item.book
        book.quantity -= item.quantity

        if book.quantity == 0:
            book.active=False
    
        book.save(update_fields=["quantity"])

    return loan_reservation

def get_active_reservation(account): # Pega a reserva ativa do usuário
    return account.reservations.filter(
        returned=False,
        canceled=False,
    ).first()

def restore_reserved_items_to_stock(loan_reservation): # Devolve itens reservados para o estoque

    for item in loan_reservation.reserved_items.all():
        book = item.book
        book.quantity += item.quantity
        book.save()