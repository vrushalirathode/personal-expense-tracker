from django.contrib import admin
from .models import Category, Transaction, Budget


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'transaction_type', 'user', 'created_at')
    list_filter = ('transaction_type',)
    search_fields = ('name', 'user__username')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('date', 'user', 'transaction_type', 'category', 'amount', 'description')
    list_filter = ('transaction_type', 'category', 'date')
    search_fields = ('description', 'category', 'user__username')


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ('user', 'month', 'year', 'amount', 'updated_at')
    list_filter = ('year', 'month')
