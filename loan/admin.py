from django.contrib import admin
from .models import LoanItem, Loan

class LoanItemInline(admin.TabularInline):
    model = LoanItem
    extra = 1

@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ("account__email", "created_at", "due_date", "returned_at", "active")
    search_list = ("account__email", "created_at", "due_date", "returned_at")
    list_filter = ("active",)

    inlines = [LoanItemInline]