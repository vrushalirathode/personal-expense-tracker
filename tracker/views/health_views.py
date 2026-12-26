from django.http import JsonResponse
from django.shortcuts import render


def home_placeholder(request):
    return render(request, 'tracker/home.html')


def health_check(request):
    return JsonResponse({'status': 'ok', 'app': 'Personal Expense Tracker'})