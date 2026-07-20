from rest_framework.views import APIView
from .serializers import RegisterSerializer, LoginSerializer, RequestPasswordResetSerializer
from rest_framework import permissions, status
from rest_framework.response import Response

class RegisterView(APIView): # View responsável por registrar um usuário
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Account created successfully"}, status=status.HTTP_201_CREATED)
    
class LoginView(APIView): # View responsável por logar um usuário
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        access_token, refresh_token = serializer.save()

        return Response({"access_token": access_token, "refresh_token": refresh_token})
    
class RequestPasswordResetView(APIView): # View responsável por solicitar a redefinição de senha de um usuário
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = RequestPasswordResetSerializer(data=request.data, context={"account":request.user})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "A password reset link has been sent to your email address"})