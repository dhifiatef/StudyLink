from .models import Notification
from accounts.models import User

def notify_user(recipient, title, message, notification_type='STATUS_CHANGE', link=None):
    if not recipient:
        return None
    return Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        notification_type=notification_type,
        link=link
    )

def notify_managers(title, message, notification_type='SYSTEM', link=None):
    managers = User.objects.filter(role__in=[User.Roles.SUPER_ADMIN, User.Roles.MANAGER], is_active=True)
    created = []
    for m in managers:
        created.append(Notification(
            recipient=m,
            title=title,
            message=message,
            notification_type=notification_type,
            link=link
        ))
    if created:
        Notification.objects.bulk_create(created)
