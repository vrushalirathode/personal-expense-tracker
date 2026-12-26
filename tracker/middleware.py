import logging
from django.db import DatabaseError, OperationalError
from django.shortcuts import render

logger = logging.getLogger(__name__)


class DatabaseErrorMiddleware:
    """Catches database connection/operational failures and renders a safe error page."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        if isinstance(exception, (OperationalError, DatabaseError)):
            logger.exception('Database error occurred while handling request.')
            return render(request, '500.html', status=503)
        return None