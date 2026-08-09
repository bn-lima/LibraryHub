from django.contrib import admin
from .models import Account, ResetPasswordToken, RegisterToken

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ["profile", "username", "email", "role", "active", "scheduled_deletion_at"]
    search_fields = ["username", "email", "role"]

@admin.register(ResetPasswordToken)
class ResetPasswordTokenAdmin(admin.ModelAdmin):
    list_display = ["account__email", "key", "created_at", "expires_at", "expired", "active"]
    search_fields = ["account__email", "key", "created_at", "expires_at"]
    list_filter = ["expired", "active"]

@admin.register(RegisterToken)
class RegisterTokenAdmin(admin.ModelAdmin):
    list_display = ["account__email", "key", "expires_at", "expired", "active"]
    search_fields = ["account__email", "key", "expires_at"]
    list_filter = ["expired", "active"]