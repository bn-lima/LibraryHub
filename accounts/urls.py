from django.urls import path, include
from .views import RequestAccountRegistrationView, LoginView, RequestPasswordResetView, RefreshAccessTokenView, ForgotPasswordRequestView,ResetPasswordView, LogoutView, ConfirmAccountActivationView

urlpatterns = [
    path("request/registration/", RequestAccountRegistrationView.as_view(), name="register"), # Requisita um registro de usuário
    path("activate/<str:register_token>/", ConfirmAccountActivationView.as_view(), name="activate"), # Ativa a conta do usuário
    path("login/", LoginView.as_view(), name="login"), # Loga um usuário
    path("logout/", LogoutView.as_view(), name="logout"), # Realiza logout

    path("refresh/", RefreshAccessTokenView.as_view(), name="refresh"), # Gera um novo access token

    path("password/", include([
        path("request/", RequestPasswordResetView.as_view(), name="request"), # Envia um email com link de reset de senha para o usuário
        path("forgot/", ForgotPasswordRequestView.as_view(), name="forgot"), # Envia um email com link de reset de senha para o usuário não logado

        path("reset/<str:reset_token>/", ResetPasswordView.as_view(), name="reset") # Muda a senha do usuário
    ]))
]