from .models import Notification


def notification_counts(request):
    if request.user.is_authenticated and getattr(request.user, 'user_type', None) == 'student':
        return {
            'unread_notifications_count': Notification.objects.filter(
                user=request.user,
                is_read=False
            ).count()
        }
    return {'unread_notifications_count': 0}
