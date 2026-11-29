from django.contrib import admin
from .models import StudentDocument

@admin.register(StudentDocument)
class StudentDocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'student', 'ticket', 'document_type', 'file_size_display', 'uploaded_by', 'uploaded_at', 'is_verified']
    list_filter = ['document_type', 'is_verified', 'uploaded_at']
    search_fields = ['title', 'student__first_name', 'student__last_name']
