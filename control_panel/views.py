from django.shortcuts import render
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.models import Account, PendingRegistration
from .serializers import AccountsListSerializer, AccountDetailSerializer, UpdateAccountSerializer, RegistrationsRequestsSerializer
from .pagination import AccountsListPagination, PendingRegistrationPagination
from .filters import AccountsListFilter, PendingRegistrationFilter
from django_filters.rest_framework import DjangoFilterBackend
from .services import get_account_by_id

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