from rest_framework.views import APIView
from rest_framework import status, permissions
from rest_framework.response import Response
from library.services import get_book_by_id
from .services import get_loan_by_account
from .serializers import QuantitySerializer, AddBookToLoanSerializer, RemoveBookFromLoanSerializer, ReserveLoanSerializer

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

class RemoveBookFromLoanView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk, *args, **kwargs):

        book = get_book_by_id(pk)

        if not book:
            return Response({"detail": "Book not found"}, status=status.HTTP_404_NOT_FOUND)

        loan = get_loan_by_account(request.user)

        if not loan.items.exists():
            return Response({"detail": "The loan has no books"}, status=status.HTTP_400_BAD_REQUEST)

        quantity_serializer = QuantitySerializer(data=request.data)
        quantity_serializer.is_valid(raise_exception=True)

        quantity = quantity_serializer.validated_data.get("quantity")

        serializer = RemoveBookFromLoanSerializer(data={}, context=({"loan": loan, "book": book, "quantity": quantity}))
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "The book quantity was updated on loan"}, status=status.HTTP_200_OK)

class ReserveLoanView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kawrgs):
        account = request.user
        loan = get_loan_by_account(account)

        if not loan:
            return Response({"detail": "The loan has no books"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = ReserveLoanSerializer(data={}, context={"account": account, "loan": loan})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Reservation was successfully"}, status=status.HTTP_201_CREATED)