import calendar
from datetime import date
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from tracker.models import Transaction
from tracker.services.analytics_service import (
    get_category_breakdown,
    get_monthly_summary,
    get_yearly_summary,
)


@login_required
def dashboard_view(request):
    today = date.today()
    try:
        selected_year = int(request.GET.get('year', today.year))
    except ValueError:
        selected_year = today.year

    try:
        selected_month = int(request.GET.get('month', today.month))
    except ValueError:
        selected_month = today.month

    if selected_month < 1 or selected_month > 12:
        selected_month = today.month

    monthly = get_monthly_summary(request.user, selected_year, selected_month)
    yearly = get_yearly_summary(request.user, selected_year)
    categories = get_category_breakdown(request.user, selected_year, selected_month)
    recent_transactions = Transaction.objects.filter(user=request.user)[:6]

    context = {
        'selected_year': selected_year,
        'selected_month': selected_month,
        'month_choices': [(m, calendar.month_name[m]) for m in range(1, 13)],
        'year_choices': list(range(today.year - 3, today.year + 2)),
        'monthly': monthly,
        'progress_width': min(monthly['budget_used_percent'], 100),
        'yearly': yearly,
        'category_items': categories['items'],
        'category_labels': categories['labels'],
        'category_amounts': categories['amounts'],
        'trend_labels': yearly['labels'],
        'trend_incomes': yearly['incomes'],
        'trend_expenses': yearly['expenses'],
        'recent_transactions': recent_transactions,
    }
    return render(request, 'tracker/dashboard.html', context)