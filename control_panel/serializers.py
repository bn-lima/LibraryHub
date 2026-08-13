from rest_framework import serializers
from accounts.models import Account

class AccountsListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Account
        fields = ("email", "role")