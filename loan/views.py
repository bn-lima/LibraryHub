from rest_framework.views import APIView
from rest_framework import status, permissions
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.response import Response
from library.services import get_book_by_id
from .services import get_loan_by_account, get_active_reservation
from .models import LoanReservation
from .pagination import LoanReservationsPagination
from .serializers import QuantitySerializer, AddBookToLoanSerializer, RemoveBookFromLoanSerializer, ReserveLoanSerializer, CancelLoanReservationSerializer, LoanDetailSerializer, LoanReservationsSerializer, LoanReservationDetailSerializer

class LoanDetailView(APIView): # View responsável por retornar os detalhes do loan do usuário
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):

        loan = get_loan_by_account(request.user) # Pega o loan do usuário logado

        response_serializer = LoanDetailSerializer(loan)

        return Response({"loan": response_serializer.data}, status=status.HTTP_200_OK)

class AddBookToLoanView(APIView): # View responsável por adicionar um livro ao loan
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk, *args, **kwargs):

        book = get_book_by_id(pk)

        if not book:
            return Response({"detail": "Book not found"}, status=status.HTTP_404_NOT_FOUND)

        quantity_serializer = QuantitySerializer(data=request.data)
        quantity_serializer.is_valid(raise_exception=True)

        quantity = quantity_serializer.validated_data.get("quantity")

        serializer = AddBookToLoanSerializer(data={}, context={"account":request.user, "quantity": quantity, "book": book})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Book quantity updated in the loan"}, status=status.HTTP_200_OK)

class RemoveBookFromLoanView(APIView): # View responsável por remover um livro do loan
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk, *args, **kwargs):

        book = get_book_by_id(pk)

        if not book:
            return Response({"detail": "Book not found"}, status=status.HTTP_404_NOT_FOUND)

        loan = get_loan_by_account(request.user)

        if not loan.items.exists(): # Verifica se o loan está vazio
            return Response({"detail": "The loan has no books"}, status=status.HTTP_400_BAD_REQUEST)

        quantity_serializer = QuantitySerializer(data=request.data) # Serializer para validar a quantidade que será removida
        quantity_serializer.is_valid(raise_exception=True)

        quantity = quantity_serializer.validated_data.get("quantity")

        serializer = RemoveBookFromLoanSerializer(data={}, context=({"loan": loan, "book": book, "quantity": quantity}))
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "The book quantity was updated on loan"}, status=status.HTTP_200_OK)

class ReserveLoanView(APIView): # View responsável por reservar um loan
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kawrgs):
        account = request.user
        loan = get_loan_by_account(account)

        if not loan.items.exists():
            return Response({"detail": "The loan has no books"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = ReserveLoanSerializer(data={}, context={"account": account, "loan": loan})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Reservation was successfully"}, status=status.HTTP_201_CREATED)

class CancelLoanReservationView(APIView): # View responsável por cancelar um loan
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):

        loan_reservation = get_active_reservation(request.user) # Verifica se o usuário tem uma reserva ativa

        if not loan_reservation: # Retorna erro caso não tenha
            return Response({"detail": "You do not have an active reservation"}, status=status.HTTP_400_BAD_REQUEST)

        if loan_reservation.picked_up: # Verifica se os livros já foram pegos pelo usuário
            return Response({"detail": "This reservation cannot be canceled because it was already picked up"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = CancelLoanReservationSerializer(data={}, context={"loan_reservation": loan_reservation})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Reservation cancelled successfully"}, status=status.HTTP_200_OK)

class LoanReservationsView(ListAPIView): # Mostra as reservas de um usuário
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = LoanReservationsSerializer
    queryset = LoanReservation.objects.all()
    pagination_class = LoanReservationsPagination

    def get_queryset(self):
        return LoanReservation.objects.filter(account=self.request.user)

class LoanReservationDetailView(RetrieveAPIView): # Mostra os detalhes de uma reserva
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = LoanReservationDetailSerializer
    queryset = LoanReservation.objects.all()