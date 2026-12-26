from datetime import date
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from tracker.forms import TransactionForm
from tracker.models import Budget, Category, Transaction
from tracker.services.analytics_service import get_monthly_summary


class ExpenseTrackerTestSuite(TestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username='vaishnavi',
            first_name='Vaishnavi',
            last_name='Patil',
            email='vaishnavi@example.com',
            password='StrongPassword@123',
        )
        self.user_b = User.objects.create_user(
            username='rahul',
            first_name='Rahul',
            last_name='Sharma',
            email='rahul@example.com',
            password='AnotherPassword@123',
        )

    def test_valid_registration_and_password_hashing(self):
        response = self.client.post(reverse('tracker:register'), {
            'username': 'newuser1',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser1@example.com',
            'password1': 'SafePass@2026',
            'password2': 'SafePass@2026',
        })
        self.assertRedirects(response, reverse('tracker:dashboard'))
        created = User.objects.get(username='newuser1')
        self.assertTrue(created.password.startswith('pbkdf2_sha256$'))
        self.assertNotEqual(created.password, 'SafePass@2026')

    def test_registration_duplicate_email_and_empty_fields(self):
        response = self.client.post(reverse('tracker:register'), {
            'username': 'dupuser',
            'first_name': '',
            'last_name': 'Test',
            'email': 'vaishnavi@example.com',
            'password1': 'SafePass@2026',
            'password2': 'SafePass@2026',
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username='dupuser').count() == 0)

    def test_valid_and_invalid_login(self):
        bad_res = self.client.post(reverse('tracker:login'), {
            'username': 'vaishnavi',
            'password': 'WrongPassword',
        })
        self.assertEqual(bad_res.status_code, 200)
        self.assertFalse(bad_res.wsgi_request.user.is_authenticated)

        good_res = self.client.post(reverse('tracker:login'), {
            'username': 'vaishnavi',
            'password': 'StrongPassword@123',
        })
        self.assertRedirects(good_res, reverse('tracker:dashboard'))

    def test_unauthorized_access_redirects_to_login(self):
        protected_urls = [
            reverse('tracker:dashboard'),
            reverse('tracker:transaction_list'),
            reverse('tracker:transaction_create'),
            reverse('tracker:budget_manage'),
            reverse('tracker:reports'),
            reverse('tracker:profile'),
        ]
        for url in protected_urls:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 302)
            self.assertIn(reverse('tracker:login'), res.url)

    def test_add_edit_delete_transaction_and_persistence(self):
        self.client.login(username='vaishnavi', password='StrongPassword@123')

        # Create
        res = self.client.post(reverse('tracker:transaction_create'), {
            'transaction_type': 'expense',
            'category': 'Food',
            'amount': '350.00',
            'date': '2026-12-19',
            'description': 'Lunch',
        })
        self.assertRedirects(res, reverse('tracker:transaction_list'))
        tx = Transaction.objects.get(user=self.user_a, description='Lunch')
        self.assertEqual(tx.amount, Decimal('350.00'))

        # Edit
        res = self.client.post(reverse('tracker:transaction_edit', args=[tx.pk]), {
            'transaction_type': 'expense',
            'category': 'Food',
            'amount': '425.50',
            'date': '2026-12-19',
            'description': 'Lunch Updated',
        })
        self.assertRedirects(res, reverse('tracker:transaction_list'))
        tx.refresh_from_db()
        self.assertEqual(tx.amount, Decimal('425.50'))
        self.assertEqual(tx.description, 'Lunch Updated')

        # Delete
        res = self.client.post(reverse('tracker:transaction_delete', args=[tx.pk]))
        self.assertRedirects(res, reverse('tracker:transaction_list'))
        self.assertFalse(Transaction.objects.filter(pk=tx.pk).exists())

    def test_invalid_amount_empty_fields_and_invalid_date(self):
        bad_amount_form = TransactionForm(data={
            'transaction_type': 'expense',
            'category': 'Food',
            'amount': '-50.00',
            'date': date.today().isoformat(),
            'description': 'Invalid negative',
        }, user=self.user_a)
        self.assertFalse(bad_amount_form.is_valid())
        self.assertIn('amount', bad_amount_form.errors)

        empty_form = TransactionForm(data={}, user=self.user_a)
        self.assertFalse(empty_form.is_valid())

        bad_date_form = TransactionForm(data={
            'transaction_type': 'expense',
            'category': 'Food',
            'amount': '100.00',
            'date': '1995-01-01',
            'description': 'Too old date',
        }, user=self.user_a)
        self.assertFalse(bad_date_form.is_valid())
        self.assertIn('date', bad_date_form.errors)

    def test_monthly_calculations_and_budget_alert(self):
        Transaction.objects.create(
            user=self.user_a, transaction_type='income', category='Salary',
            amount=Decimal('10000.00'), date=date(2026, 12, 1),
        )
        Transaction.objects.create(
            user=self.user_a, transaction_type='expense', category='Food',
            amount=Decimal('3000.00'), date=date(2026, 12, 5),
        )
        Transaction.objects.create(
            user=self.user_a, transaction_type='expense', category='Travel',
            amount=Decimal('2500.00'), date=date(2026, 12, 10),
        )
        Budget.objects.create(
            user=self.user_a, month=12, year=2026, amount=Decimal('5000.00')
        )

        summary = get_monthly_summary(self.user_a, 2026, 12)
        self.assertEqual(summary['total_income'], Decimal('10000.00'))
        self.assertEqual(summary['total_expense'], Decimal('5500.00'))
        self.assertEqual(summary['remaining_balance'], Decimal('4500.00'))
        self.assertTrue(summary['is_over_budget'])

    def test_multiple_users_data_isolation(self):
        tx_a = Transaction.objects.create(
            user=self.user_a, transaction_type='expense', category='Shopping',
            amount=Decimal('999.00'), date=date(2026, 12, 15), description='Private A',
        )

        # User B logs in and cannot see, edit, or delete User A's record
        self.client.login(username='rahul', password='AnotherPassword@123')
        list_res = self.client.get(reverse('tracker:transaction_list'))
        self.assertNotContains(list_res, 'Private A')

        edit_res = self.client.get(reverse('tracker:transaction_edit', args=[tx_a.pk]))
        self.assertEqual(edit_res.status_code, 404)

        del_res = self.client.post(reverse('tracker:transaction_delete', args=[tx_a.pk]))
        self.assertEqual(del_res.status_code, 404)
        self.assertTrue(Transaction.objects.filter(pk=tx_a.pk).exists())

    def test_search_and_date_filter(self):
        Transaction.objects.create(
            user=self.user_a, transaction_type='expense', category='Food',
            amount=Decimal('200.00'), date=date(2026, 12, 2), description='Pizza',
        )
        Transaction.objects.create(
            user=self.user_a, transaction_type='expense', category='Travel',
            amount=Decimal('800.00'), date=date(2026, 11, 20), description='Bus Ticket',
        )

        self.client.login(username='vaishnavi', password='StrongPassword@123')
        res = self.client.get(reverse('tracker:transaction_list'), {
            'search': 'Pizza',
            'start_date': '2026-12-01',
            'end_date': '2026-12-31',
        })
        self.assertContains(res, 'Pizza')
        self.assertNotContains(res, 'Bus Ticket')

    def test_category_management_and_duplicate_block(self):
        self.client.login(username='vaishnavi', password='StrongPassword@123')
        self.client.post(reverse('tracker:category_manage'), {
            'name': 'Hostel',
            'transaction_type': 'expense',
        })
        self.assertTrue(Category.objects.filter(user=self.user_a, name='Hostel').exists())

        # Duplicate should not create a second Hostel category
        self.client.post(reverse('tracker:category_manage'), {
            'name': 'Hostel',
            'transaction_type': 'expense',
        })
        self.assertEqual(Category.objects.filter(user=self.user_a, name='Hostel').count(), 1)

    def test_budget_update_or_create(self):
        self.client.login(username='vaishnavi', password='StrongPassword@123')
        self.client.post(reverse('tracker:budget_manage'), {
            'month': 12, 'year': 2026, 'amount': '6000.00',
        })
        self.client.post(reverse('tracker:budget_manage'), {
            'month': 12, 'year': 2026, 'amount': '7500.00',
        })
        budgets = Budget.objects.filter(user=self.user_a, month=12, year=2026)
        self.assertEqual(budgets.count(), 1)
        self.assertEqual(budgets.first().amount, Decimal('7500.00'))

    def test_csv_and_pdf_export_endpoints(self):
        Transaction.objects.create(
            user=self.user_a, transaction_type='expense', category='Education',
            amount=Decimal('1200.00'), date=date(2026, 12, 18), description='Books',
        )
        self.client.login(username='vaishnavi', password='StrongPassword@123')

        csv_res = self.client.get(reverse('tracker:reports'), {
            'month': 12, 'year': 2026, 'export': 'csv',
        })
        self.assertEqual(csv_res.status_code, 200)
        self.assertEqual(csv_res['Content-Type'], 'text/csv')
        self.assertIn(b'Books', csv_res.content)

        pdf_res = self.client.get(reverse('tracker:reports'), {
            'month': 12, 'year': 2026, 'export': 'pdf',
        })
        self.assertEqual(pdf_res.status_code, 200)
        self.assertEqual(pdf_res['Content-Type'], 'application/pdf')
        self.assertTrue(pdf_res.content.startswith(b'%PDF'))