from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum, Count, Q
from django.utils import timezone
from .models import Commission
from .forms import MarkCommissionReceivedForm, CommissionEditForm
from .services import record_commission_received
from universities.models import University
from accounts.models import User
from accounts.decorators import manager_required
from activity_logs.utils import log_activity

@login_required
def commission_list(request):
    """Dedicated Commission Tracking Module (Requirement 12 & 3)"""
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'ALL').upper()
    uni_filter = request.GET.get('university', '')
    agent_filter = request.GET.get('agent', '')
    sort = request.GET.get('sort', '-created_at')

    commissions = Commission.objects.select_related(
        'ticket', 'student', 'university', 'marketing_employee'
    ).all()

    # Filter for marketing staff
    if request.user.role == User.Roles.MARKETING_EMPLOYEE:
        commissions = commissions.filter(marketing_employee=request.user)

    if query:
        commissions = commissions.filter(
            Q(student__first_name__icontains=query) |
            Q(student__last_name__icontains=query) |
            Q(ticket__ticket_id__icontains=query) |
            Q(payment_reference__icontains=query) |
            Q(university__name__icontains=query)
        )

    if status_filter != 'ALL' and status_filter in [Commission.Status.PENDING, Commission.Status.RECEIVED, Commission.Status.CANCELLED]:
        commissions = commissions.filter(status=status_filter)

    if uni_filter:
        commissions = commissions.filter(university_id=uni_filter)

    if agent_filter:
        commissions = commissions.filter(marketing_employee_id=agent_filter)

    sort_mapping = {
        'newest': '-created_at',
        'oldest': 'created_at',
        'amount_high': '-amount',
        'amount_low': 'amount',
    }
    commissions = commissions.order_by(sort_mapping.get(sort, '-created_at'))

    # Dynamic KPI Calculations
    base_qs = Commission.objects.all() if request.user.is_manager else Commission.objects.filter(marketing_employee=request.user)
    total_commission = base_qs.aggregate(total=Sum('amount'))['total'] or 0.00
    received_commission = base_qs.filter(status=Commission.Status.RECEIVED).aggregate(total=Sum('amount'))['total'] or 0.00
    pending_commission = base_qs.filter(status=Commission.Status.PENDING).aggregate(total=Sum('amount'))['total'] or 0.00

    now = timezone.now()
    this_month_commission = base_qs.filter(
        status=Commission.Status.RECEIVED,
        received_date__year=now.year,
        received_date__month=now.month
    ).aggregate(total=Sum('amount'))['total'] or 0.00

    paginator = Paginator(commissions, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    universities = University.objects.filter(is_active=True)
    agents = User.objects.filter(role__in=[User.Roles.MARKETING_EMPLOYEE, User.Roles.MANAGER])

    mark_form = MarkCommissionReceivedForm(initial={'received_date': timezone.now().date()})

    return render(request, 'commissions/commission_list.html', {
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'selected_uni': uni_filter,
        'selected_agent': agent_filter,
        'selected_sort': sort,
        'total_commission': total_commission,
        'received_commission': received_commission,
        'pending_commission': pending_commission,
        'this_month_commission': this_month_commission,
        'universities': universities,
        'agents': agents,
        'mark_form': mark_form,
    })

@login_required
@manager_required
def mark_received(request, pk):
    """Mark commission as Received via Modal Dialog"""
    commission = get_object_or_404(Commission, pk=pk)
    if request.method == 'POST':
        form = MarkCommissionReceivedForm(request.POST)
        if form.is_valid():
            record_commission_received(
                commission=commission,
                received_date=form.cleaned_data['received_date'],
                payment_reference=form.cleaned_data['payment_reference'],
                notes=form.cleaned_data.get('notes'),
                user=request.user
            )
            messages.success(request, f'Commission for {commission.student.full_name} marked as Received (Ref: {form.cleaned_data["payment_reference"]}).')
        else:
            messages.error(request, 'Please provide valid payment details.')
    return redirect(request.META.get('HTTP_REFERER', 'commissions:commission_list'))

@login_required
@manager_required
def commission_edit(request, pk):
    commission = get_object_or_404(Commission, pk=pk)
    if request.method == 'POST':
        form = CommissionEditForm(request.POST, instance=commission)
        if form.is_valid():
            comm = form.save()
            # sync with ticket status
            ticket = comm.ticket
            ticket.commission_status = comm.status
            ticket.commission_amount = comm.amount
            ticket.save()
            log_activity(request.user, f'Edited commission details #{comm.id}', object_repr=f'Commission #{comm.id}')
            messages.success(request, 'Commission details updated successfully.')
            return redirect('commissions:commission_list')
    else:
        form = CommissionEditForm(instance=commission)
    return render(request, 'commissions/commission_form.html', {'form': form, 'commission': commission})
