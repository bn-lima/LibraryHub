from django.shortcuts import render
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework import permissions, status
from accounts.models import Account
from .serializers import AccountsListSerializer, AccountDetailSerializer
from .pagination import AccountsListPagination
from.filters import AccountsListFilter
from django_filters.rest_framework import DjangoFilterBackend

class AccountsListView(ListAPIView):
    permission_classes = [permissions.IsAdminUser]
    queryset = Account.objects.all()
    serializer_class = AccountsListSerializer
    pagination_class = AccountsListPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = AccountsListFilter

class AccountDetailView(RetrieveAPIView):
    permission_classes = [permissions.IsAdminUser]
    queryset = Account.objects.all()
    serializer_class = AccountDetailSerializer