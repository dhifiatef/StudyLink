from django.utils import timezone
from .models import Commission
from registrations.models import StudentTicket, TicketStatusHistory
from notifications.services import notify_user
from activity_logs.utils import log_activity

def record_commission_received(commission, received_date=None, payment_reference=None, notes=None, user=None):
    """Records commission payment receipt, syncs ticket and appends timeline entry"""
    rec_date = received_date or timezone.now().date()
    commission.status = Commission.Status.RECEIVED
    commission.received_date = rec_date
    if payment_reference:
        commission.payment_reference = payment_reference
    if notes:
        existing_notes = commission.notes or ""
        commission.notes = existing_notes + "\n" + f"[Payment Received on {rec_date}]: {notes}"
    commission.save()

    ticket = commission.ticket
    ticket.commission_status = StudentTicket.CommissionStatus.RECEIVED
    ticket.save()

    TicketStatusHistory.objects.create(
        ticket=ticket,
        stage="Commission Received",
        status_badge="success",
        description=f"Payment of {commission.formatted_amount} received from {commission.university.name}. Ref: {payment_reference or 'N/A'}.",
        author=user
    )

    log_activity(
        user,
        f"Received commission of {commission.formatted_amount} for Ticket #{ticket.ticket_id}",
        object_repr=f"Commission #{commission.id}"
    )

    if ticket.marketing_employee:
        notify_user(
            recipient=ticket.marketing_employee,
            title="Commission Received! 💰",
            message=f"Commission of {commission.formatted_amount} for {ticket.student.full_name} has been received.",
            notification_type="COMMISSION",
            link=f"/registrations/tickets/{ticket.pk}/"
        )
    return commission
