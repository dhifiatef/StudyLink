from .models import StudentTicket, TicketStatusHistory
from commissions.models import Commission
from notifications.services import notify_user
from activity_logs.utils import log_activity

def create_ticket_with_timeline(student, university, program, intake, marketing_employee, notes=None, priority='NORMAL', commission_amount=None, study_level='BACHELOR', study_field='', is_research_based=False):
    """Service to create a student ticket, establish initial commission record and initial timeline step"""
    calc_amount = commission_amount
    if calc_amount is None:
        if university.commission_type == 'PERCENTAGE':
            calc_amount = (program.tuition_fee * university.default_commission_rate) / 100
        else:
            calc_amount = university.default_commission_rate

    ticket = StudentTicket.objects.create(
        student=student,
        study_level=study_level,
        study_field=study_field,
        is_research_based=is_research_based,
        university=university,
        program=program,
        intake=intake,
        marketing_employee=marketing_employee,
        assigned_employee=marketing_employee,
        notes=notes,
        priority=priority,
        commission_amount=calc_amount or 1000.00,
        commission_currency=program.currency or 'USD'
    )

    # Initial timeline entry
    TicketStatusHistory.objects.create(
        ticket=ticket,
        stage='Student Ticket Created',
        status_badge='info',
        description=f'Ticket initiated for {program.name} at {university.name} (Intake: {intake}).',
        author=marketing_employee
    )

    # Auto create commission entry
    Commission.objects.create(
        ticket=ticket,
        student=student,
        university=university,
        marketing_employee=marketing_employee,
        amount=ticket.commission_amount,
        currency=ticket.commission_currency,
        status=Commission.Status.PENDING,
        notes=f'Commission for ticket {ticket.ticket_id}'
    )

    log_activity(marketing_employee, f'Created Ticket #{ticket.ticket_id} for student {student.full_name}', object_repr=ticket.ticket_id)
    return ticket

def update_ticket_stage(ticket, stage_name, new_reg_status=None, new_app_status=None, new_emgs=None, notes=None, user=None):
    """Updates ticket statuses and appends a structured timeline entry"""
    changes = []
    if new_reg_status and new_reg_status != ticket.registration_status:
        ticket.registration_status = new_reg_status
        changes.append(f'Registration status updated to: {ticket.get_registration_status_display()}')

    if new_app_status and new_app_status != ticket.application_status:
        ticket.application_status = new_app_status
        changes.append(f'Application status updated to: {ticket.get_application_status_display()}')

    if new_emgs and new_emgs != ticket.emgs_progress:
        ticket.emgs_progress = new_emgs
        changes.append(f'EMGS Progress updated to {new_emgs}')

    ticket.save()

    desc = notes or ("; ".join(changes) if changes else stage_name)
    TicketStatusHistory.objects.create(
        ticket=ticket,
        stage=stage_name,
        status_badge='success' if ('Registered' in stage_name or 'Approved' in stage_name) else 'info',
        description=desc,
        author=user
    )

    log_activity(user, f'Updated Ticket #{ticket.ticket_id} stage: {stage_name}', object_repr=ticket.ticket_id)

    recipients = set(filter(None, [ticket.marketing_employee, ticket.assigned_employee]))
    for recipient in recipients:
        if user and recipient != user:
            notify_user(
                recipient=recipient,
                title=f'Ticket #{ticket.ticket_id} Status Updated',
                message=f'{ticket.student.full_name}: {stage_name}',
                notification_type='STATUS_CHANGE',
                link=f'/registrations/tickets/{ticket.pk}/'
            )
    return ticket
