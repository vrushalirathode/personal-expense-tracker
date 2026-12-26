import calendar
from decimal import Decimal
from django.db.models import Q, Sum
from django.utils.dateparse import parse_date
from tracker.models import (
    Budget,
    Category,
    DEFAULT_EXPENSE_CATEGORIES,
    DEFAULT_INCOME_CATEGORIES,
    Transaction,
)


def get_user_categories(user, transaction_type=None):
    """Returns default + user custom categories without duplicates."""
    expense_cats = list(DEFAULT_EXPENSE_CATEGORIES)
    income_cats = list(DEFAULT_INCOME_CATEGORIES)

    custom_cats = Category.objects.filter(user=user)
    for cat in custom_cats:
        target = expense_cats if cat.transaction_type == 'expense' else income_cats
        if cat.name not in target:
            target.append(cat.name)

    if transaction_type == 'expense':
        return expense_cats
    if transaction_type == 'income':
        return income_cats
    return {'expense': expense_cats, 'income': income_cats}


def get_monthly_summary(user, year, month):
    """Calculates monthly income, expense, remaining balance, and budget progress."""
    qs = Transaction.objects.filter(user=user, date__year=year, date__month=month)

    total_income = qs.filter(transaction_type='income').aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    total_expense = qs.filter(transaction_type='expense').aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    remaining_balance = total_income - total_expense

    budget_obj = Budget.objects.filter(user=user, year=year, month=month).first()
    budget_amount = budget_obj.amount if budget_obj else Decimal('0.00')
    budget_remaining = budget_amount - total_expense if budget_obj else Decimal('0.00')

    if budget_amount > Decimal('0.00'):
        budget_used_percent = round(float((total_expense / budget_amount) * 100), 1)
    else:
        budget_used_percent = 0.0

    return {
        'year': year,
        'month': month,
        'month_name': calendar.month_name[month],
        'total_income': total_income,
        'total_expense': total_expense,
        'remaining_balance': remaining_balance,
        'budget_amount': budget_amount,
        'budget_remaining': budget_remaining,
        'budget_used_percent': budget_used_percent,
        'has_budget': budget_obj is not None,
        'is_over_budget': budget_obj is not None and total_expense > budget_amount,
        'is_near_budget': budget_obj is not None and 80.0 <= budget_used_percent <= 100.0,
    }


def get_yearly_summary(user, year):
    """Returns month-by-month income/expense series and yearly totals."""
    rows = (
        Transaction.objects.filter(user=user, date__year=year)
        .values('date__month', 'transaction_type')
        .annotate(total=Sum('amount'))
    )

    monthly_income = [0.0] * 12
    monthly_expense = [0.0] * 12

    for row in rows:
        idx = row['date__month'] - 1
        amount = float(row['total'] or 0)
        if row['transaction_type'] == 'income':
            monthly_income[idx] = amount
        else:
            monthly_expense[idx] = amount

    yearly_income = sum(monthly_income)
    yearly_expense = sum(monthly_expense)

    return {
        'year': year,
        'labels': [calendar.month_abbr[m] for m in range(1, 13)],
        'incomes': monthly_income,
        'expenses': monthly_expense,
        'yearly_income': Decimal(str(round(yearly_income, 2))),
        'yearly_expense': Decimal(str(round(yearly_expense, 2))),
        'yearly_balance': Decimal(str(round(yearly_income - yearly_expense, 2))),
    }


def get_category_breakdown(user, year, month):
    """Returns expense totals grouped by category for charts and reports."""
    rows = (
        Transaction.objects.filter(
            user=user,
            transaction_type='expense',
            date__year=year,
            date__month=month,
        )
        .values('category')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    grand_total = sum((r['total'] for r in rows), Decimal('0.00'))
    items = []
    labels = []
    amounts = []

    for row in rows:
        amt = row['total'] or Decimal('0.00')
        pct = round(float((amt / grand_total) * 100), 1) if grand_total > 0 else 0.0
        items.append({'category': row['category'], 'amount': amt, 'percent': pct})
        labels.append(row['category'])
        amounts.append(float(amt))

    return {
        'items': items,
        'labels': labels,
        'amounts': amounts,
        'grand_total': grand_total,
    }


def filter_transactions(user, params):
    """Filters transactions strictly for the logged-in user."""
    qs = Transaction.objects.filter(user=user)

    search = params.get('search', '').strip()
    tx_type = params.get('transaction_type', '').strip()
    category = params.get('category', '').strip()
    start_date_str = params.get('start_date', '').strip()
    end_date_str = params.get('end_date', '').strip()
    month_str = params.get('month', '').strip()
    year_str = params.get('year', '').strip()

    if search:
        qs = qs.filter(Q(description__icontains=search) | Q(category__icontains=search))
    if tx_type in ('income', 'expense'):
        qs = qs.filter(transaction_type=tx_type)
    if category:
        qs = qs.filter(category=category)

    if start_date_str:
        parsed_start = parse_date(start_date_str)
        if parsed_start:
            qs = qs.filter(date__gte=parsed_start)

    if end_date_str:
        parsed_end = parse_date(end_date_str)
        if parsed_end:
            qs = qs.filter(date__lte=parsed_end)

    if month_str.isdigit() and 1 <= int(month_str) <= 12:
        qs = qs.filter(date__month=int(month_str))

    if year_str.isdigit():
        qs = qs.filter(date__year=int(year_str))

    return qs