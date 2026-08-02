from django.contrib import admin
from .models import LoanItem, Loan, LoanReservation, ReservedItem

class LoanItemInline(admin.TabularInline):
    model = LoanItem
    extra = 1

@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ("account__email", "created_at", "active")
    search_fields = ("account__email", "created_at",)
    list_filter = ("active",)

    inlines = [LoanItemInline]

class ReservedItemInline(admin.TabularInline):
    extra = 1
    model = ReservedItem

@admin.register(LoanReservation)
class LoanReservationAdmin(admin.ModelAdmin):
    list_display = ("loan", "account__email", "created_at", "due_date", "returned", "returned_at", "overdue", "canceled", "picked_up")
    search_fields = ("loan__id", "account__email", "created_at", "due_date", "returned_at")
    list_filter = ("returned", "overdue", "canceled", "picked_up")

    inlines = [ReservedItemInline]