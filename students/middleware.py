import logging
import time

from django.shortcuts import render

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware:
    """Logs every request: method, path, timestamp, duration, and response status."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        logger.info('[REQUEST]  %s  %-6s  %s', timestamp, request.method, request.path)

        start = time.perf_counter()
        response = self.get_response(request)
        duration_ms = (time.perf_counter() - start) * 1000

        logger.info(
            '[RESPONSE] %s  %-6s  %s  →  %d  (%.1f ms)',
            timestamp, request.method, request.path, response.status_code, duration_ms,
        )
        return response


class SecurityHeadersMiddleware:
    """Adds security-related HTTP headers to every response."""

    HEADERS = {
        'X-Frame-Options': 'DENY',
        'X-Content-Type-Options': 'nosniff',
        'X-XSS-Protection': '1; mode=block',
        'Referrer-Policy': 'strict-origin-when-cross-origin',
        'Permissions-Policy': 'geolocation=(), microphone=(), camera=()',
    }

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        for header, value in self.HEADERS.items():
            response[header] = value
        return response


class ErrorHandlingMiddleware:
    """Catches unhandled exceptions and renders a friendly error page (500)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        logger.error('Unhandled exception on %s: %s', request.path, exception, exc_info=True)
        return render(
            request,
            'students/error.html',
            {
                'error_title': 'Something went wrong',
                'error_detail': str(exception),
            },
            status=500,
        )
