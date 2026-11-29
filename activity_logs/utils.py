from .models import ActivityLog

def log_activity(user, action, object_repr=None, ip=None):
    try:
        user_obj = user if (user and user.is_authenticated) else None
        ActivityLog.objects.create(
            user=user_obj,
            action=action,
            object_repr=object_repr,
            ip_address=ip
        )
    except Exception as e:
        print(f"Activity logging error: {e}")
