from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .selectors import get_dashboard_metrics
from registrations.models import StudentTicket
from commissions.models import Commission
from accounts.models import User

@login_required
def index(request):
    metrics = get_dashboard_metrics(request.user)

    tickets_qs = StudentTicket.objects.select_related('student', 'university', 'program', 'marketing_employee')
    if request.user.role == User.Roles.MARKETING_EMPLOYEE:
        tickets_qs = tickets_qs.filter(marketing_employee=request.user)
    
    recent_tickets = tickets_qs.order_by('-created_at')[:8]

    commissions_qs = Commission.objects.select_related('student', 'university', 'ticket')
    if request.user.role == User.Roles.MARKETING_EMPLOYEE:
        commissions_qs = commissions_qs.filter(marketing_employee=request.user)
    recent_commissions = commissions_qs.order_by('-created_at')[:6]

    return render(request, 'dashboard/index.html', {
        'metrics': metrics,
        'recent_tickets': recent_tickets,
        'recent_commissions': recent_commissions,
    })
