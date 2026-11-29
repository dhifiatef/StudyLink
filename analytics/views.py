import json
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib import messages
from accounts.models import User
from universities.models import University, Program
from registrations.models import StudentTicket
from students.models import Student
from analytics.selectors import (
    get_financial_bi_data,
    get_funnel_bi_data,
    get_demographic_bi_data,
    get_program_bi_data,
    get_alert_bi_data,
    get_full_bi_dashboard_data
)
from analytics.exporters import export_analytics_csv
from analytics.models import StagnantAlertRecord

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def _check_analytics_permission(user):
    """Ensure user has permission to access Advanced Analytics (Manager / Super Admin)."""
    return user.is_authenticated and (user.is_superuser or user.role == User.Roles.MANAGER)

@login_required
def analytics_dashboard(request):
    if not _check_analytics_permission(request.user):
        messages.error(request, "Access restricted: Advanced Analytics & BI is only accessible by Managers and Administrators.")
        return redirect('dashboard:index')

    # Parse query parameters for filters
    filters = {}
    if request.GET.get('university'):
        filters['university'] = request.GET.get('university')
    if request.GET.get('consultant'):
        filters['consultant'] = request.GET.get('consultant')
    if request.GET.get('intake'):
        filters['intake'] = request.GET.get('intake')
    if request.GET.get('nationality'):
        filters['nationality'] = request.GET.get('nationality')
    if request.GET.get('degree_level'):
        filters['degree_level'] = request.GET.get('degree_level')

    active_tab = request.GET.get('tab', 'financial')
    if active_tab == 'forecast':
        active_tab = 'financial'

    # Retrieve active BI sections
    financial_data = get_financial_bi_data(filters)
    funnel_data = get_funnel_bi_data(filters)
    demographic_data = get_demographic_bi_data(filters)
    program_data = get_program_bi_data(filters)
    alert_data = get_alert_bi_data(filters)

    # Dropdown filter choices
    universities = University.objects.filter(is_active=True).order_by('name')
    consultants = User.objects.filter(
        role__in=[User.Roles.MARKETING_EMPLOYEE, User.Roles.MANAGER],
        is_active=True
    ).order_by('first_name', 'last_name')
    
    intakes = StudentTicket.objects.exclude(intake__isnull=True).exclude(intake='').values_list('intake', flat=True).distinct()
    nationalities = Student.objects.exclude(nationality__isnull=True).exclude(nationality='').values_list('nationality', flat=True).distinct().order_by('nationality')

    context = {
        'active_tab': active_tab,
        'filters': filters,
        'universities': universities,
        'consultants': consultants,
        'intakes': intakes,
        'nationalities': nationalities,
        'financial_data': financial_data,
        'funnel_data': funnel_data,
        'demographic_data': demographic_data,
        'program_data': program_data,
        'alert_data': alert_data,
        
        'financial_json': json.dumps(financial_data, cls=DecimalEncoder),
        'funnel_json': json.dumps(funnel_data, cls=DecimalEncoder),
        'demographic_json': json.dumps(demographic_data, cls=DecimalEncoder),
        'program_json': json.dumps(program_data, cls=DecimalEncoder),
        'alert_json': json.dumps(alert_data, cls=DecimalEncoder),
    }

    return render(request, 'analytics/analytics_dashboard.html', context)

@login_required
def api_financial(request):
    if not _check_analytics_permission(request.user):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    filters = request.GET.dict()
    data = get_financial_bi_data(filters)
    return JsonResponse(data, safe=False, encoder=DecimalEncoder)

@login_required
def api_funnel(request):
    if not _check_analytics_permission(request.user):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    filters = request.GET.dict()
    data = get_funnel_bi_data(filters)
    return JsonResponse(data, safe=False, encoder=DecimalEncoder)

@login_required
def api_demographics(request):
    if not _check_analytics_permission(request.user):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    filters = request.GET.dict()
    data = get_demographic_bi_data(filters)
    return JsonResponse(data, safe=False, encoder=DecimalEncoder)

@login_required
def api_programs(request):
    if not _check_analytics_permission(request.user):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    filters = request.GET.dict()
    data = get_program_bi_data(filters)
    return JsonResponse(data, safe=False, encoder=DecimalEncoder)

@login_required
def api_alerts(request):
    if not _check_analytics_permission(request.user):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    filters = request.GET.dict()
    data = get_alert_bi_data(filters)
    return JsonResponse(data, safe=False, encoder=DecimalEncoder)

@login_required
def export_analytics_view(request, dataset_type):
    if not _check_analytics_permission(request.user):
        return HttpResponseForbidden("Forbidden")
    filters = request.GET.dict()
    return export_analytics_csv(dataset_type, filters)

@login_required
def resolve_stagnant_alert(request, ticket_id):
    if not _check_analytics_permission(request.user):
        return HttpResponseForbidden("Forbidden")
    ticket = get_object_or_404(StudentTicket, id=ticket_id)
    from django.utils import timezone
    ticket.last_activity_at = timezone.now()
    ticket.save(update_fields=['last_activity_at'])
    
    StagnantAlertRecord.objects.filter(ticket=ticket).update(is_resolved=True)
    messages.success(request, f"Ticket {ticket.ticket_id} activity updated and alert resolved.")
    return redirect(f"{redirect('analytics:dashboard').url}?tab=alerts")
