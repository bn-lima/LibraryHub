from rest_framework.views import APIView
from .serializers import ConfirmAccountActivationSerializer, LoginSerializer, PasswordResetRequestSerializer, RefreshAccessTokenSerializer, ForgotPasswordRequestSerializer, ResetPasswordSerializer, RequestAccountRegistrationSerializer
from rest_framework import permissions, status
from rest_framework.response import Response
from .services import revoke_all_account_refresh_tokens

class RequestAccountRegistrationView(APIView): # View responsável por requisitar um registro de usuário
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = RequestAccountRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "A confirmation email was sent to you"}, status=status.HTTP_200_OK)

class ConfirmAccountActivationView(APIView): # View responsável ativar a conta do usuário
    permission_classes = [permissions.AllowAny]

    def post(self, request, register_token, *args, **kwargs):

        if not register_token:
            return Response({"detail": "register_token is required"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = ConfirmAccountActivationSerializer(data=request.data, context={"register_token": register_token,})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Account activated successfully"}, status=status.HTTP_200_OK)

class LoginView(APIView): # View responsável por logar um usuário
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        access_token, refresh_token = serializer.save()

        return Response({"access_token": access_token, "refresh_token": refresh_token}, status=status.HTTP_200_OK)

class LogoutView(APIView): # Invalida todos os refresh tokens do usuário
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        revoke_all_account_refresh_tokens(request.user)
        return Response({"message": "Logout successful"}, status=status.HTTP_200_OK)
    
class RefreshAccessTokenView(APIView): # View responsável por gerar um novo access token
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = RefreshAccessTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_access_token = serializer.save()

        return Response({"new_access_token": new_access_token}, status=status.HTTP_200_OK)

class RequestPasswordResetView(APIView): # View responsável por solicitar a redefinição de senha de um usuário (Precisa estar logado)
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = PasswordResetRequestSerializer(data=request.data, context={"account":request.user})
        serializer.is_valid(raise_exception=True)
        _, email = serializer.save()

        return Response({"message": "A password reset link has been sent to your email address", "email":email.as_string()}, status=status.HTTP_200_OK)
    
class ForgotPasswordRequestView(APIView): # Envia uma solicitação de reset de senha para usuários que esqueceram a senha (Não precisa estar logado)
    permission_classes = [permissions.AllowAny]

    def post(self, request, *arg, **kwargs):
        serializer = ForgotPasswordRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        _, email = serializer.save()

        return Response({"message": "A password reset link has been sent to your email address", "email":email.as_string()}, status=status.HTTP_200_OK)

class ResetPasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, reset_token, *args, **kwargs):

        if not reset_token:
            return Response({"detail": "reset_token is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ResetPasswordSerializer(data=request.data, context={"reset_token":reset_token})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"message": "Password updated successfully"}, status=status.HTTP_200_OK)