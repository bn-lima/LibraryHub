from rest_framework import serializers
from .models import Account
from .validators import PASSWORD_VALIDATOR

class RegisterSerializer(serializers.ModelSerializer): # Serializer responsável por registrar um usuário
    confirm_password = serializers.CharField(max_length=250, required=True)

    class Meta:
        model = Account
        fields = ["username", "email", "password", "confirm_password"]

        extra_kwargs = { # Adiciona parâmetros extras nos campos password e confirm_password
            "confirm_password": {"validators": [PASSWORD_VALIDATOR], "write_only": True},
            "password": {"validators": [PASSWORD_VALIDATOR], "write_only": True}
        }

    def validate(self, data):

        if data["password"] != data["confirm_password"]: # Verifica se a senha e confirmar senha são iguais
            raise serializers.ValidationError("Passwords do not match")
        
        return data
    
    def create(self, validated_data):
        # Remove password e confirm_password dos dados validados
        password = validated_data.pop("password")
        validated_data.pop("confirm_password")

        account = Account.objects.create(**validated_data) # Cria uma instância de Account
        account.set_password(password) # Define password de forma segura na instância
        account.save()

        return account