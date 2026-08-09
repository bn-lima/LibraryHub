from django.core.validators import RegexValidator

PASSWORD_VALIDATOR = RegexValidator(
    regex = r"^\S{8,}$",
    message = "The password must contain at least 8 characters"
)

USERNAME_VALIDATOR = RegexValidator(
    regex=r"^\S{5,150}$",
    message="Username deve ter entre 5 e 150 caracteres e não conter espaços"
)