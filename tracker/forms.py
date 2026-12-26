from datetime import date
from decimal import Decimal
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import (
    Budget,
    Category,
    DEFAULT_EXPENSE_CATEGORIES,
    DEFAULT_INCOME_CATEGORIES,
    Transaction,
)


class BootstrapFormMixin:
    """Applies Bootstrap 5 CSS classes to all form widgets automatically."""

    def _apply_bootstrap_classes(self):
        for field in self.fields.values():
            widget = field.widget
            existing_class = widget.attrs.get('class', '')
            if isinstance(widget, forms.Select):
                base_class = 'form-select'
            elif isinstance(widget, forms.CheckboxInput):
                base_class = 'form-check-input'
            else:
                base_class = 'form-control'
            if base_class not in existing_class:
                widget.attrs['class'] = f'{existing_class} {base_class}'.strip()


class RegisterForm(BootstrapFormMixin, UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True, label='First Name')
    last_name = forms.CharField(max_length=50, required=True, label='Last Name')
    email = forms.EmailField(required=True, label='Email Address')

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap_classes()

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap_classes()


class TransactionForm(BootstrapFormMixin, forms.ModelForm):
    category = forms.ChoiceField(choices=[])

    class Meta:
        model = Transaction
        fields = ('transaction_type', 'category', 'amount', 'date', 'description')
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'amount': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01', 'placeholder': '0.00'}),
            'description': forms.TextInput(attrs={'placeholder': 'Optional note (e.g., Groceries)'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        if not self.initial.get('date') and not self.instance.pk:
            self.initial['date'] = date.today().isoformat()

        expense_cats = list(DEFAULT_EXPENSE_CATEGORIES)
        income_cats = list(DEFAULT_INCOME_CATEGORIES)
        if user is not None and user.is_authenticated:
            for cat in Category.objects.filter(user=user):
                target = expense_cats if cat.transaction_type == 'expense' else income_cats
                if cat.name not in target:
                    target.append(cat.name)

        all_cats = list(dict.fromkeys(expense_cats + income_cats))
        self.fields['category'].choices = [(c, c) for c in all_cats]
        self._apply_bootstrap_classes()

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is None or amount <= Decimal('0.00'):
            raise forms.ValidationError('Amount must be greater than 0.')
        return amount

    def clean_date(self):
        tx_date = self.cleaned_data.get('date')
        if tx_date is None:
            raise forms.ValidationError('Please enter a valid date.')
        if tx_date.year < 2000 or tx_date.year > date.today().year + 1:
            raise forms.ValidationError('Date must be between year 2000 and next year.')
        return tx_date


class BudgetForm(BootstrapFormMixin, forms.ModelForm):
    MONTH_CHOICES = [
        (1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'),
        (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'),
        (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December'),
    ]

    month = forms.TypedChoiceField(choices=MONTH_CHOICES, coerce=int)
    year = forms.IntegerField(min_value=2000, max_value=2100)

    class Meta:
        model = Budget
        fields = ('month', 'year', 'amount')
        widgets = {
            'amount': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01', 'placeholder': 'e.g., 15000.00'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        today = date.today()
        if not self.initial.get('month'):
            self.initial['month'] = today.month
        if not self.initial.get('year'):
            self.initial['year'] = today.year
        self._apply_bootstrap_classes()

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is None or amount <= Decimal('0.00'):
            raise forms.ValidationError('Budget amount must be greater than 0.')
        return amount


class CategoryForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name', 'transaction_type')
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g., Rent, Subscriptions, Bonus'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self._apply_bootstrap_classes()

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if not name:
            raise forms.ValidationError('Category name cannot be empty.')
        return name.title()

    def clean(self):
        cleaned_data = super().clean()
        name = cleaned_data.get('name')
        tx_type = cleaned_data.get('transaction_type')
        if self.user and name and tx_type:
            defaults = DEFAULT_EXPENSE_CATEGORIES if tx_type == 'expense' else DEFAULT_INCOME_CATEGORIES
            if name in defaults or Category.objects.filter(
                user=self.user, name__iexact=name, transaction_type=tx_type
            ).exists():
                raise forms.ValidationError(f'Category "{name}" already exists for {tx_type}.')
        return cleaned_data


class ProfileUpdateForm(BootstrapFormMixin, forms.ModelForm):
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap_classes()

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Another account already uses this email.')
        return email