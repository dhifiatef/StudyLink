from django.contrib import admin
from .models import StudentTicket, TicketStatusHistory

class TicketStatusHistoryInline(admin.TabularInline):
    model = TicketStatusHistory
    extra = 0
    readonly_fields = ['created_at']

@admin.register(StudentTicket)
class StudentTicketAdmin(admin.ModelAdmin):
    list_display = ['ticket_id', 'student', 'university', 'program', 'intake', 'application_status', 'registration_status', 'commission_status', 'priority', 'marketing_employee', 'created_at']
    list_filter = ['application_status', 'registration_status', 'commission_status', 'priority', 'university', 'marketing_employee']
    search_fields = ['ticket_id', 'student__first_name', 'student__last_name', 'student__student_id', 'student__passport_number']
    inlines = [TicketStatusHistoryInline]

@admin.register(TicketStatusHistory)
class TicketStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'stage', 'status_badge', 'author', 'created_at']
    list_filter = ['stage', 'status_badge', 'created_at']
    search_fields = ['ticket__ticket_id', 'description']
