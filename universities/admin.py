from django.contrib import admin
from .models import University, Program, CommissionRule

class ProgramInline(admin.TabularInline):
    model = Program
    extra = 1

class CommissionRuleInline(admin.TabularInline):
    model = CommissionRule
    extra = 1

@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'institution_type', 'country', 'city', 'commission_type', 'default_commission_rate', 'is_active']
    list_filter = ['country', 'institution_type', 'commission_type', 'is_active']
    search_fields = ['name', 'code', 'city', 'contact_person', 'email']
    inlines = [ProgramInline, CommissionRuleInline]

@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ['name', 'university', 'degree_level', 'tuition_fee', 'currency', 'is_active']
    list_filter = ['degree_level', 'university', 'is_active']
    search_fields = ['name', 'university__name']
