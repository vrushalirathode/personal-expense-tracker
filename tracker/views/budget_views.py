import calendar
from datetime import date
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from tracker.forms import BudgetForm
from tracker.models import Budget, Transaction
from tracker.services.analytics_service import (
    get_category_breakdown,
    get_monthly_summary,
    get_yearly_summary,
)
from tracker.services.export_service import (
    export_transactions_csv,
    export_transactions_pdf,
)


@login_required
def budget_manage_view(request):
    if request.method == 'POST':
        form = BudgetForm(request.POST)
        if form.is_valid():
            month = form.cleaned_data['month']
            year = form.cleaned_data['year']
            amount = form.cleaned_data['amount']
            _, created = Budget.objects.update_or_create(
                user=request.user,
                month=month,
                year=year,
                defaults={'amount': amount},
            )
            action = 'set' if created else 'updated'
            messages.success(
                request,
                f'Budget for {calendar.month_name[month]} {year} {action} to Rs. {amount:.2f}!',
            )
            return redirect('tracker:budget_manage')
    else:
        form = BudgetForm()

    budgets = Budget.objects.filter(user=request.user)
    budget_rows = []
    for b in budgets:
        summary = get_monthly_summary(request.user, b.year, b.month)
        budget_rows.append({
            'obj': b,
            'month_name': calendar.month_name[b.month],
            'spent': summary['total_expense'],
            'remaining': summary['budget_remaining'],
            'percent': summary['budget_used_percent'],
            'progress_width': min(summary['budget_used_percent'], 100),
            'is_over': summary['is_over_budget'],
        })

    return render(request, 'tracker/budgets.html', {
        'form': form,
        'budget_rows': budget_rows,
    })


@login_required
@require_POST
def budget_delete_view(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    budget.delete()
    messages.info(request, 'Monthly budget deleted.')
    return redirect('tracker:budget_manage')


@login_required
def reports_view(request):
    today = date.today()
    try:
        selected_year = int(request.GET.get('year', today.year))
    except ValueError:
        selected_year = today.year

    try:
        selected_month = int(request.GET.get('month', today.month))
    except ValueError:
        selected_month = today.month

    if selected_month < 0 or selected_month > 12:
        selected_month = today.month

    if selected_month == 0:
        transactions = Transaction.objects.filter(user=request.user, date__year=selected_year)
        yearly = get_yearly_summary(request.user, selected_year)
        summary = {
            'total_income': yearly['yearly_income'],
            'total_expense': yearly['yearly_expense'],
            'remaining_balance': yearly['yearly_balance'],
        }
        period_label = f'Full Year {selected_year}'
        category_data = {'items': [], 'grand_total': yearly['yearly_expense']}
    else:
        transactions = Transaction.objects.filter(
            user=request.user,
            date__year=selected_year,
            date__month=selected_month,
        )
        summary = get_monthly_summary(request.user, selected_year, selected_month)
        period_label = f'{calendar.month_name[selected_month]} {selected_year}'
        category_data = get_category_breakdown(request.user, selected_year, selected_month)

    export_type = request.GET.get('export', '').lower()
    if export_type == 'csv':
        filename = f'expenses_{selected_year}_{selected_month:02d}.csv'
        return export_transactions_csv(transactions, filename=filename)
    if export_type == 'pdf':
        filename = f'expenses_{selected_year}_{selected_month:02d}.pdf'
        return export_transactions_pdf(
            request.user,
            transactions,
            summary,
            period_label,
            filename=filename,
        )

    month_choices = [(0, 'Full Year')] + [(m, calendar.month_name[m]) for m in range(1, 13)]
    year_choices = list(range(today.year - 3, today.year + 2))

    return render(request, 'tracker/reports.html', {
        'selected_year': selected_year,
        'selected_month': selected_month,
        'month_choices': month_choices,
        'year_choices': year_choices,
        'period_label': period_label,
        'summary': summary,
        'yearly_summary': get_yearly_summary(request.user, selected_year),
        'category_data': category_data,
        'transactions': transactions,
    })