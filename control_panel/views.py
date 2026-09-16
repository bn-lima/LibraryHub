from django.shortcuts import render
from rest_framework.generics import ListAPIView, RetrieveAPIView, UpdateAPIView
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.models import Account, PendingRegistration
from library.models import Book
from .serializers import AccountsListSerializer, AccountDetailSerializer, UpdateAccountSerializer, RegistrationsRequestsSerializer, BooksListSerializer, BookDetailSerializer, BookSerializer, LoanListSerializer, LoanDetailSerializer, LoanToggleStatusSerializer, AddNewItemToLoanSerializer, DeleteItemFromLoanSerializer, CreateAccountLoanSerializer, CreateAccountLoanReservationSerializer, LoanReservationDetailSerializer, MarkReservationAsPickedUpSerializer, LoanReservationsListSerializer, MarkReservationAsReturnedSerializer, ExtendLoanReservationDueDateSerializer, CancelAccountReservationSerializer
from .pagination import AccountsListPagination, PendingRegistrationPagination, BookListPagination, LoanListPagination, LoanReservationsListPagination
from .filters import AccountsListFilter, PendingRegistrationFilter, BookListFilter, LoanListFilter, LoanReservationsListFilter
from django_filters.rest_framework import DjangoFilterBackend
from .services import get_account_by_id, get_loan_by_id, get_book_by_id, get_loan_reservation_by_id
from loan.models import Loan, LoanReservation

# Account
class AccountsListView(ListAPIView): # Mostra uma lista de contas
    permission_classes = [permissions.IsAdminUser]
    queryset = Account.objects.all()
    serializer_class = AccountsListSerializer
    pagination_class = AccountsListPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = AccountsListFilter

class AccountDetailView(RetrieveAPIView): # Mostra os detalhes de uma conta
    permission_classes = [permissions.IsAdminUser]
    queryset = Account.objects.all()
    serializer_class = AccountDetailSerializer

class UpdateAccountView(APIView): # Atualiza dados de uma conta
    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, pk, *args, **kwargs):

        account = get_account_by_id(pk) # Pega a conta com o id correspondente a pk

        if not account: # Retorna erro caso não encontre
            return Response({"detail": "Account not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = UpdateAccountSerializer(instance=account, data=request.data, context={"authenticated_account":request.user})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Account updated successfully"}, status=status.HTTP_200_OK)

# PendingRegistration
class RegistrationsRequestsListView(ListAPIView): # Lista as requisições de registro
    permission_classes = [permissions.IsAdminUser]
    queryset = PendingRegistration.objects.all()
    serializer_class = RegistrationsRequestsSerializer
    pagination_class = PendingRegistrationPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = PendingRegistrationFilter

class RegistrationRequestDetailView(RetrieveAPIView): # Mostra os detalhes de uma requisição de registro
    permission_classes = [permissions.IsAdminUser]
    queryset = PendingRegistration.objects.all()
    serializer_class = RegistrationsRequestsSerializer

# Library
class BooksListView(ListAPIView): # Lista os livros
    permission_classes = [permissions.IsAuthenticated]
    queryset = Book.objects.all()
    serializer_class = BooksListSerializer
    pagination_class = BookListPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = BookListFilter

    def list(self, request, *args, **kwargs):
        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        return super().list(request, *args, **kwargs)

class BookDetailView(RetrieveAPIView): # Mostra os detalhes de um livro
    permission_classes = [permissions.IsAuthenticated]
    queryset = Book.objects.all()
    serializer_class = BookDetailSerializer

    def retrieve(self, request, *args, **kwargs):
        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        return super().retrieve(request, *args, **kwargs)

class RegisterBookView(APIView): # Registra um livro no sistema
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):

        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        serializer = BookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Book registered successfully"}, status=status.HTTP_201_CREATED)

class UpdateBookView(UpdateAPIView): # Atualiza dados de um livro
    permission_classes = [permissions.IsAuthenticated]
    queryset = Book.objects.all()
    serializer_class = BookSerializer

    def update(self, request, *args, **kwargs):
        if request.user.role != "Employee":
            return Response({"You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        return super().update(request, *args, **kwargs)

# Loan

class LoanListView(ListAPIView): # Mostra uma lista de loans
    permission_classes = [permissions.IsAuthenticated]
    queryset = Loan.objects.all()
    serializer_class = LoanListSerializer
    pagination_class = LoanListPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = LoanListFilter

    def list(self, request, *args, **kwargs):
        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)
        return super().list(request, *args, **kwargs)

class LoanDetailView(RetrieveAPIView): # Mostra os detalhes de um loan
    permission_classes = [permissions.IsAuthenticated]
    queryset = Loan.objects.all()
    serializer_class = LoanDetailSerializer

    def retrieve(self, request, *args, **kwargs):
        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)
        return super().retrieve(request, *args, **kwargs)

class LoanToggleStatusView(APIView): # Atualiza o status do loan
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk, *args, **kwargs):

        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        loan = get_loan_by_id(pk) # Pega o loan pelo id

        if not loan: # Retorna erro caso não encontre
            return Response({"detail": "Loan not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = LoanToggleStatusSerializer(data=request.data, context={"loan":loan})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Loan status updated successfully"}, status=status.HTTP_200_OK)

class AddNewItemToLoanView(APIView): # Adiciona livro ao loan
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk, book_id, *args, **kwargs):

        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        loan = get_loan_by_id(pk) # Pega o loan com pk passado no path

        if not loan:
            return Response({"detail": "loan not found"}, status=status.HTTP_404_NOT_FOUND)

        book = get_book_by_id(book_id) # Pega book com book_id passado no path

        if not book:
            return Response({"detail": "book not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddNewItemToLoanSerializer(data=request.data, context={"loan":loan, "book":book})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Book added to loan successfully"}, status=status.HTTP_201_CREATED)

class DeleteItemFromLoanView(APIView): # Remove livros do loan
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk, book_id, *args, **kwargs):

        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        loan = get_loan_by_id(pk) # Pega o loan com pk passado no path

        if not loan:
            return Response({"detail": "loan not found"}, status=status.HTTP_404_NOT_FOUND)

        book = get_book_by_id(book_id) # Pega book com book_id passado no path

        if not book:
            return Response({"detail": "book not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = DeleteItemFromLoanSerializer(data=request.data, context= {"loan":loan, "book":book})
        serializer.is_valid(raise_exception=True)
        quantity_decreased = serializer.save()

        if not quantity_decreased: # Devolve respostas personalizadas de acordo com a quantidade removida
            return Response({"message": "Book completely removed from loan"}, status=status.HTTP_200_OK)
        return Response({"message": "The book quantity was decreased from serializer"}, status=status.HTTP_200_OK)

class CreateAccountLoanView(APIView): # Pega ou cria um loan de uma conta específica
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk, *args, **kwargs):

        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        account = get_account_by_id(pk) # Verifica se a conta existe

        if not account:
            return Response({"detail": "Account not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = CreateAccountLoanSerializer(data={}, context={"account":account})
        serializer.is_valid(raise_exception=True)
        loan, is_loan_newly_created = serializer.save()

        response_serializer = LoanDetailSerializer(instance=loan) # Serializa loan

        if is_loan_newly_created: # Devolve respostas personalizadas caso o loan exista ou não
            return Response({"message": "Loan was created successfully", "loan": response_serializer.data})
        return Response({"message": "This user already has an active loan", "loan":response_serializer.data})

class AccountLoansListView(ListAPIView): # Lista os loans de um usuário
    permission_classes = [permissions.IsAuthenticated]
    queryset = Loan.objects.all()
    serializer_class = LoanListSerializer
    pagination_class = LoanListPagination           

    def list(self, request, *args, **kwargs):
        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        account = Account.objects.filter(id=kwargs.get("pk")).first() # Busca id com id específico

        if not account: # Retorna erro caso não encontre
            return Response({"detail": "account not found"}, status=status.HTTP_404_NOT_FOUND)
        
        return super().list(request, *args, **kwargs)

    def get_queryset(self): # Retorna queryset personalizado

        return Loan.objects.filter(account__id=self.kwargs.get("pk")) # Retorna os loans da conta

# Reservation
class CreateAccountLoanReservationView(APIView): # Cria uma reserva de loan para o usuário
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk, loan_id, *args, **kwargs):

        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        account = get_account_by_id(pk) # Pega conta pelo id

        if not account:
            return Response({"detail": "account not found"}, status=status.HTTP_404_NOT_FOUND)

        loan = get_loan_by_id(loan_id) # Pega loan pelo id

        if not loan:
            return Response({"detail": "loan not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = CreateAccountLoanReservationSerializer(data={}, context={"account":account, "loan":loan})
        serializer.is_valid(raise_exception=True)
        loan_reservation = serializer.save()

        response_serializer = LoanReservationDetailSerializer(instance=loan_reservation)

        return Response({"message": "Reservation was created successfully", "loan_reservation": response_serializer.data})

class LoanReservationsListView(ListAPIView): # Lista as reservas
    permission_classes = [permissions.IsAuthenticated]
    queryset = LoanReservation.objects.all()
    serializer_class = LoanReservationsListSerializer
    pagination_class = LoanReservationsListPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = LoanReservationsListFilter

    def list(self, request, *args, **kwargs):

        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)
        return super().list(request, *args, **kwargs)

class LoanReservationDetailView(RetrieveAPIView): # Mostra os detalhes de uma reserva
    permission_classes = [permissions.IsAuthenticated]
    queryset = LoanReservation.objects.all()
    serializer_class = LoanReservationDetailSerializer

    def retrieve(self, request, *args, **kwargs):

        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)
        return super().retrieve(request, *args, **kwargs)
        
class MarkReservationAsPickedUpView(APIView): # Marca reserva como retirada
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk, *args, **kwargs):

        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        loan_reservation = get_loan_reservation_by_id(pk) # Pega reserva pelo id

        if not loan_reservation:
            return Response({"detail": "Loan reservation not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = MarkReservationAsPickedUpSerializer(data={}, context={"loan_reservation": loan_reservation})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "The reservation was picked up successfully"}, status=status.HTTP_200_OK)

class MarkReservationAsReturnedView(APIView): # Marca uma reserva como retornada
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk, *args, **kwargs):

        if request.user.role != "Employee":
            return Response({"detail": "You are not allowed to access this endpoint"}, status=status.HTTP_403_FORBIDDEN)

        loan_reservation = get_loan_reservation_by_id(pk) # Pega loan pelo id

        if not loan_reservation:
            return Response({"detail": "Loan reservation not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = MarkReservationAsReturnedSerializer(data={}, context={"loan_reservation": loan_reservation})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Loan reservation was returned successfully"}, status=status.HTTP_200_OK)

class ExtendLoanReservationDueDateView(APIView): # Define um prazo de devolução personalizado
    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk, *args, **kwargs):

        loan_reservation = get_loan_reservation_by_id(pk) # Pega a reserva pelo id

        if not loan_reservation:
            return Response({"detail": "Loan reservation not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ExtendLoanReservationDueDateSerializer(
            data=request.data,
            instance=loan_reservation,
            context={
                "authenticated_account": request.user
            }
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Due date updated successfully"}, status=status.HTTP_200_OK)

class CancelAccountReservationView(APIView): # Cancela uma reserva
    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk, *args, **kwargs):

        loan_reservation = get_loan_reservation_by_id(pk)

        if not loan_reservation:
            return Response({"detail": "loan_reservation not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = CancelAccountReservationSerializer(data=request.data, context={"authenticated_account":request.user, "loan_reservation": loan_reservation})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "loan_reservation canceled successfully"}, status=status.HTTP_200_OK)