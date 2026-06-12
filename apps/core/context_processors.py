from django.conf import settings


def site_context(request):
    unread_notifications = 0
    if request.user.is_authenticated:
        try:
            unread_notifications = request.user.notifications.filter(is_read=False).count()
        except Exception:
            unread_notifications = 0
    return {
        "SITE_NAME": getattr(settings, "SITE_NAME", "SaruraHub"),
        "SITE_TAGLINE": getattr(settings, "SITE_TAGLINE", ""),
        "unread_notifications_count": unread_notifications,
    }
