from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied

def role_required(allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('accounts:login')
            if request.user.is_superuser or request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('dashboard:index')
        return _wrapped_view
    return decorator

def super_admin_required(view_func):
    return role_required(['SUPER_ADMIN'])(view_func)

def manager_required(view_func):
    return role_required(['SUPER_ADMIN', 'MANAGER'])(view_func)

def staff_required(view_func):
    return role_required(['SUPER_ADMIN', 'MANAGER', 'MARKETING_EMPLOYEE', 'REGISTRATION_STAFF'])(view_func)
