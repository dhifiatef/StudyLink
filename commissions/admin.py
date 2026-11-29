from django.contrib import admin
from .models import Commission

@admin.register(Commission)
class CommissionAdmin(admin.ModelAdmin):
    list_display = ['id', 'ticket', 'student', 'university', 'marketing_employee', 'amount', 'currency', 'status', 'received_date', 'payment_reference']
    list_filter = ['status', 'currency', 'university', 'marketing_employee']
    search_fields = ['ticket__ticket_id', 'student__first_name', 'student__last_name', 'payment_reference']
