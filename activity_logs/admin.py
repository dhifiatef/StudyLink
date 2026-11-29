from django.contrib import admin
from .models import ActivityLog

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['created_at', 'user', 'action', 'object_repr', 'ip_address']
    list_filter = ['action', 'created_at']
    search_fields = ['user__username', 'action', 'object_repr']
