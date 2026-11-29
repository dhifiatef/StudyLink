from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum, Count
from django.utils import timezone
from accounts.decorators import manager_required
from .exporters import export_to_csv, export_to_excel
from students.models import Student
from registrations.models import StudentTicket
from commissions.models import Commission
from universities.models import University
from accounts.models import User

@login_required
@manager_required
def report_center(request):
    report_type = request.GET.get('report_type', 'TICKETS')
    export_format = request.GET.get('export', '')
    from_date = request.GET.get('from_date', '')
    to_date = request.GET.get('to_date', '')
    uni_id = request.GET.get('university', '')
    agent_id = request.GET.get('agent', '')
    status = request.GET.get('status', '')

    universities = University.objects.filter(is_active=True)
    agents = User.objects.filter(role__in=[User.Roles.MARKETING_EMPLOYEE, User.Roles.MANAGER])

    results = []
    headers = []
    rows = []

    if report_type == 'TICKETS':
        headers = ['Ticket ID', 'Student ID', 'Student Name', 'Passport', 'University', 'Program', 'Intake', 'Application Status', 'Registration Status', 'Commission Status', 'Amount ($)', 'Marketing Agent', 'Created Date']
        qs = StudentTicket.objects.select_related('student', 'university', 'program', 'marketing_employee').all()

        if from_date:
            qs = qs.filter(created_at__date__gte=from_date)
        if to_date:
            qs = qs.filter(created_at__date__lte=to_date)
        if uni_id:
            qs = qs.filter(university_id=uni_id)
        if agent_id:
            qs = qs.filter(marketing_employee_id=agent_id)
        if status:
            qs = qs.filter(registration_status=status)

        for t in qs:
            rows.append([
                t.ticket_id,
                t.student.student_id,
                t.student.full_name,
                t.student.passport_number or 'N/A',
                t.university.name,
                t.program.name,
                t.intake,
                t.get_application_status_display(),
                t.get_registration_status_display(),
                t.get_commission_status_display(),
                float(t.commission_amount),
                t.marketing_employee.display_name if t.marketing_employee else 'Unassigned',
                t.created_at.strftime('%Y-%m-%d')
            ])
        results = qs[:50]

    elif report_type == 'COMMISSIONS':
        headers = ['Commission ID', 'Ticket ID', 'Student Name', 'University', 'Amount', 'Currency', 'Status', 'Payment Ref', 'Received Date', 'Agent', 'Created Date']
        qs = Commission.objects.select_related('ticket', 'student', 'university', 'marketing_employee').all()

        if from_date:
            qs = qs.filter(created_at__date__gte=from_date)
        if to_date:
            qs = qs.filter(created_at__date__lte=to_date)
        if uni_id:
            qs = qs.filter(university_id=uni_id)
        if agent_id:
            qs = qs.filter(marketing_employee_id=agent_id)
        if status:
            qs = qs.filter(status=status)

        for c in qs:
            rows.append([
                f'COMM-{c.id}',
                c.ticket.ticket_id,
                c.student.full_name,
                c.university.name,
                float(c.amount),
                c.currency,
                c.get_status_display(),
                c.payment_reference or 'Pending',
                c.received_date.strftime('%Y-%m-%d') if c.received_date else 'N/A',
                c.marketing_employee.display_name if c.marketing_employee else 'Unassigned',
                c.created_at.strftime('%Y-%m-%d')
            ])
        results = qs[:50]

    elif report_type == 'STUDENTS':
        headers = ['Student ID', 'Full Name', 'Email', 'Phone', 'Nationality', 'Passport Number', 'Total Tickets', 'Registered By', 'Created Date']
        qs = Student.objects.select_related('created_by').prefetch_related('tickets').all()

        if from_date:
            qs = qs.filter(created_at__date__gte=from_date)
        if to_date:
            qs = qs.filter(created_at__date__lte=to_date)

        for s in qs:
            rows.append([
                s.student_id,
                s.full_name,
                s.email,
                s.phone,
                s.nationality,
                s.passport_number or 'N/A',
                s.tickets.count(),
                s.created_by.display_name if s.created_by else 'N/A',
                s.created_at.strftime('%Y-%m-%d')
            ])
        results = qs[:50]

    if export_format == 'csv':
        filename = f"StudyLink_{report_type.lower()}_report_{timezone.now().strftime('%Y%m%d')}"
        return export_to_csv(filename, headers, rows)
    elif export_format == 'excel':
        filename = f"StudyLink_{report_type.lower()}_report_{timezone.now().strftime('%Y%m%d')}"
        return export_to_excel(filename, report_type, headers, rows)

    return render(request, 'reports/report_center.html', {
        'report_type': report_type,
        'from_date': from_date,
        'to_date': to_date,
        'selected_uni': uni_id,
        'selected_agent': agent_id,
        'selected_status': status,
        'universities': universities,
        'agents': agents,
        'results': results,
        'headers': headers,
        'rows_count': len(rows),
    })
