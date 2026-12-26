from django.urls import path
from tracker.views import (
    auth_views,
    budget_views,
    dashboard_views,
    health_views,
    transaction_views,
)

app_name = 'tracker'

urlpatterns = [
    path('', health_views.home_placeholder, name='home'),
    path('health/', health_views.health_check, name='health'),
    path('register/', auth_views.register_view, name='register'),
    path('login/', auth_views.login_view, name='login'),
    path('logout/', auth_views.logout_view, name='logout'),
    path('profile/', auth_views.profile_view, name='profile'),
    path('dashboard/', dashboard_views.dashboard_view, name='dashboard'),
    path('transactions/', transaction_views.transaction_list_view, name='transaction_list'),
    path('transactions/add/', transaction_views.transaction_create_view, name='transaction_create'),
    path('transactions/<int:pk>/edit/', transaction_views.transaction_edit_view, name='transaction_edit'),
    path('transactions/<int:pk>/delete/', transaction_views.transaction_delete_view, name='transaction_delete'),
    path('categories/', transaction_views.category_manage_view, name='category_manage'),
    path('categories/<int:pk>/delete/', transaction_views.category_delete_view, name='category_delete'),
    path('budgets/', budget_views.budget_manage_view, name='budget_manage'),
    path('budgets/<int:pk>/delete/', budget_views.budget_delete_view, name='budget_delete'),
    path('reports/', budget_views.reports_view, name='reports'),
]