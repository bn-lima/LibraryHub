from django.core.mail import EmailMessage

def send_password_reset_email(email, reset_token): # Envia email de reset de senha
    reset_link = f"http://0.0.0.0:8000/account/password/reset/{reset_token}/"

    email_message = EmailMessage(
        subject = "Password Reset Request",
        body = f"""
Hello,

We received a request to reset your password.

Click the link below to create a new password:

{reset_link}

This link will expire in 15 minutes.

If you didn't request a password reset, you can safely ignore this email.
""",
        to = [email]
    )

    email_message.send()
    return email_message

def send_email_confirmation(email, register_token): # Envia email de confirmação para o usuário (Confirmar email do usuário)
    link = f"http://0.0.0.0:8000/account/activate/{register_token}/"

    email_message = EmailMessage(
    subject = "Confirm your email",
    body = f"Click the link below to confirm your email:\n{link}",
    to=[email]
    )

    email_message.send()
    return email_message
