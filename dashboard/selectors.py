from django.db.models import Count, Sum, Q, Avg
from django.utils import timezone
from students.models import Student
from registrations.models import StudentTicket
from commissions.models import Commission
from universities.models import University
from accounts.models import User

def get_dashboard_metrics(user):
    now = timezone.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # Base querysets
    tickets_qs = StudentTicket.objects.all()
    commissions_qs = Commission.objects.all()
    students_qs = Student.objects.all()

    # Scope if marketing employee
    if user.role == User.Roles.MARKETING_EMPLOYEE:
        tickets_qs = tickets_qs.filter(Q(marketing_employee=user) | Q(assigned_employee=user))
        commissions_qs = commissions_qs.filter(marketing_employee=user)
        students_qs = students_qs.filter(created_by=user)

    total_students = students_qs.count()
    new_registrations_this_month = tickets_qs.filter(created_at__gte=month_start).count()
    
    registered_students = tickets_qs.filter(registration_status=StudentTicket.RegistrationStatus.REGISTERED).count()
    pending_applications = tickets_qs.filter(registration_status__in=[
        StudentTicket.RegistrationStatus.PENDING,
        StudentTicket.RegistrationStatus.IN_PROGRESS,
        StudentTicket.RegistrationStatus.EMGS_APPLIED
    ]).count()

    # Commission metrics
    total_commission = commissions_qs.aggregate(total=Sum('amount'))['total'] or 0.00
    commission_received = commissions_qs.filter(status=Commission.Status.RECEIVED).aggregate(total=Sum('amount'))['total'] or 0.00
    commission_pending = commissions_qs.filter(status=Commission.Status.PENDING).aggregate(total=Sum('amount'))['total'] or 0.00
    
    this_month_commission = commissions_qs.filter(
        status=Commission.Status.RECEIVED,
        received_date__year=now.year,
        received_date__month=now.month
    ).aggregate(total=Sum('amount'))['total'] or 0.00

    active_employees = User.objects.filter(is_active=True, role__in=[User.Roles.MARKETING_EMPLOYEE, User.Roles.REGISTRATION_STAFF, User.Roles.MANAGER]).count()
    active_universities = University.objects.filter(is_active=True).count()

    total_tickets_count = tickets_qs.count()
    conversion_rate = round((registered_students / total_tickets_count * 100), 1) if total_tickets_count > 0 else 0

    return {
        'total_students': total_students,
        'new_registrations_this_month': new_registrations_this_month,
        'registered_students': registered_students,
        'pending_applications': pending_applications,
        'total_commission': total_commission,
        'commission_received': commission_received,
        'commission_pending': commission_pending,
        'this_month_commission': this_month_commission,
        'active_employees': active_employees,
        'active_universities': active_universities,
        'conversion_rate': conversion_rate,
        'total_tickets_count': total_tickets_count,
    }
