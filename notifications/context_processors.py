from .models import Notification


def notification_count(request):
    """Context processor to add unread notification count to every template."""
    if request.user.is_authenticated:
        count = Notification.objects.filter(recipient=request.user, is_read=False).count()
        return {'unread_notification_count': count}
    return {'unread_notification_count': 0}
