from django.contrib import admin
from .models import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'full_name', 'email', 'phone', 'nationality', 'passport_number', 'created_by', 'created_at']
    list_filter = ['nationality', 'gender', 'created_at']
    search_fields = ['student_id', 'first_name', 'last_name', 'email', 'phone', 'passport_number']
