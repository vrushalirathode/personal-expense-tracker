from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from tracker.forms import CategoryForm, TransactionForm
from tracker.models import (
    Category,
    DEFAULT_EXPENSE_CATEGORIES,
    DEFAULT_INCOME_CATEGORIES,
    Transaction,
)
from tracker.services.analytics_service import filter_transactions, get_user_categories


@login_required
def transaction_list_view(request):
    transactions = filter_transactions(request.user, request.GET)

    filtered_income = transactions.filter(transaction_type='income').aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')
    filtered_expense = transactions.filter(transaction_type='expense').aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    expense_cats = get_user_categories(request.user, 'expense')
    income_cats = get_user_categories(request.user, 'income')
    all_categories = list(dict.fromkeys(expense_cats + income_cats))

    context = {
        'transactions': transactions,
        'all_categories': all_categories,
        'filtered_income': filtered_income,
        'filtered_expense': filtered_expense,
        'filtered_balance': filtered_income - filtered_expense,
        'filters': {
            'search': request.GET.get('search', '').strip(),
            'transaction_type': request.GET.get('transaction_type', '').strip(),
            'category': request.GET.get('category', '').strip(),
            'start_date': request.GET.get('start_date', '').strip(),
            'end_date': request.GET.get('end_date', '').strip(),
        },
    }
    return render(request, 'tracker/transactions.html', context)


@login_required
def transaction_create_view(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST, user=request.user)
        if form.is_valid():
            tx = form.save(commit=False)
            tx.user = request.user
            tx.save()
            messages.success(request, f'{tx.transaction_type.capitalize()} of Rs. {tx.amount} added!')
            return redirect('tracker:transaction_list')
    else:
        form = TransactionForm(user=request.user)

    return render(request, 'tracker/transaction_form.html', {
        'form': form,
        'page_title': 'Add Transaction',
        'submit_label': 'Save Transaction',
        'expense_cats': get_user_categories(request.user, 'expense'),
        'income_cats': get_user_categories(request.user, 'income'),
    })


@login_required
def transaction_edit_view(request, pk):
    tx = get_object_or_404(Transaction, pk=pk, user=request.user)

    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=tx, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction updated successfully!')
            return redirect('tracker:transaction_list')
    else:
        form = TransactionForm(instance=tx, user=request.user)

    return render(request, 'tracker/transaction_form.html', {
        'form': form,
        'page_title': 'Edit Transaction',
        'submit_label': 'Update Transaction',
        'expense_cats': get_user_categories(request.user, 'expense'),
        'income_cats': get_user_categories(request.user, 'income'),
    })


@login_required
@require_POST
def transaction_delete_view(request, pk):
    tx = get_object_or_404(Transaction, pk=pk, user=request.user)
    tx.delete()
    messages.info(request, 'Transaction deleted.')
    return redirect('tracker:transaction_list')


@login_required
def category_manage_view(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, user=request.user)
        if form.is_valid():
            cat = form.save(commit=False)
            cat.user = request.user
            cat.save()
            messages.success(request, f'Category "{cat.name}" added!')
            return redirect('tracker:category_manage')
    else:
        form = CategoryForm(user=request.user)

    custom_categories = Category.objects.filter(user=request.user)
    return render(request, 'tracker/categories.html', {
        'form': form,
        'default_expense_cats': DEFAULT_EXPENSE_CATEGORIES,
        'default_income_cats': DEFAULT_INCOME_CATEGORIES,
        'custom_categories': custom_categories,
    })


@login_required
@require_POST
def category_delete_view(request, pk):
    cat = get_object_or_404(Category, pk=pk, user=request.user)
    cat.delete()
    messages.info(request, f'Custom category "{cat.name}" removed.')
    return redirect('tracker:category_manage')