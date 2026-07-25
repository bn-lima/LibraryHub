from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework import status, permissions
from rest_framework.response import Response
from library.services import get_book_by_id
from .serializers import QuantitySerializer, AddBookToLoanSerializer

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