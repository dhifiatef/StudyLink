from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'department', 'is_active', 'is_approved']
    list_filter = ['role', 'is_active', 'is_approved', 'department']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Study Link Role & Profile', {
            'fields': ('role', 'job_title', 'department', 'phone', 'avatar', 'is_approved')
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Study Link Role & Profile', {
            'fields': ('role', 'job_title', 'department', 'phone', 'is_approved')
        }),
    )
