from rest_framework import serializers
from accounts.models import Account

class AccountsListSerializer(serializers.ModelSerializer):
    account_id = serializers.SerializerMethodField()
    
    class Meta:
        model = Account
        fields = ("email", "role", "account_id")

    def get_account_id(self, obj):
        return int(obj.id)

class AccountDetailSerializer(serializers.ModelSerializer):
    account_id = serializers.SerializerMethodField()

    class Meta:
        model = Account
        fields = ("profile", "email", "username", "role", "account_id")

    def get_account_id(self, obj):
        return int(obj.id)