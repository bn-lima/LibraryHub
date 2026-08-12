from django.contrib import admin
from .models import Account, ResetPasswordToken, RegisterToken, PendingRegistration

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ["profile", "username", "email", "role"]
    search_fields = ["username", "email", "role"]

@admin.register(ResetPasswordToken)
class ResetPasswordTokenAdmin(admin.ModelAdmin):
    list_display = ["account__email", "key", "created_at", "expires_at", "expired", "active"]
    search_fields = ["account__email", "key", "created_at", "expires_at"]
    list_filter = ["expired", "active"]

@admin.register(RegisterToken)
class RegisterTokenAdmin(admin.ModelAdmin):
    list_display = ["key", "expires_at", "expired", "active"]
    search_fields = ["key", "expires_at"]
    list_filter = ["expired", "active"]

@admin.register(PendingRegistration)
class PendingRegistrationAdmin(admin.ModelAdmin):
    list_display = ["email", "expires_at", "expired", "active"]
    search_fields = ["email", "expires_at"]
    list_filter = ["expired", "active"]