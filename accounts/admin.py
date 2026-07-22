from django.contrib import admin
from .models import Account, ResetPasswordToken

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ["username", "email", "role"]
    search_fields = ["username", "email", "role"]

@admin.register(ResetPasswordToken)
class ResetPasswordTokenAdmin(admin.ModelAdmin):
    list_display = ["account__email", "key", "created_at", "expires_at", "expired", "active"]
    search_fields = ["account__email", "key", "created_at", "expires_at"]
    list_filter = ["expired", "active"]