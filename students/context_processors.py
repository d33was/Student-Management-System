def theme_processor(request):
    """Injects the user's preferred theme (from session) into every template context."""
    return {
        'theme': request.session.get('theme', 'light'),
        'items_per_page': request.session.get('items_per_page', 10),
    }
