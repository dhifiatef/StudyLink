import random
from django.db import models
from django.conf import settings
from django.utils import timezone
from students.models import Student
from universities.models import University, Program

class StudentTicket(models.Model):
    class ApplicationStatus(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        SUBMITTED = 'SUBMITTED', 'Application Submitted'
        UNDER_REVIEW = 'UNDER_REVIEW', 'Under University Review'
        CONDITIONAL_OFFER = 'CONDITIONAL_OFFER', 'Conditional Offer'
        ACCEPTED = 'ACCEPTED', 'University Accepted / Full Offer'
        REJECTED = 'REJECTED', 'Application Rejected'
        CANCELLED = 'CANCELLED', 'Cancelled'

    class RegistrationStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pending Registration'
        IN_PROGRESS = 'IN_PROGRESS', 'Registration in Progress'
        EMGS_APPLIED = 'EMGS_APPLIED', 'EMGS Visa Applied'
        EMGS_APPROVED = 'EMGS_APPROVED', 'EMGS Visa Approved (VAL)'
        REGISTERED = 'REGISTERED', 'Registered (Completed)'
        DEFERRED = 'DEFERRED', 'Deferred Intake'
        REJECTED = 'REJECTED', 'Rejected / Cancelled'

    class CommissionStatus(models.TextChoices):
        PENDING = 'PENDING', 'Commission Pending'
        RECEIVED = 'RECEIVED', 'Commission Received'
        CANCELLED = 'CANCELLED', 'Commission Cancelled'

    class StudyLevel(models.TextChoices):
        BACHELOR = 'BACHELOR', "Bachelor’s Degree"
        MASTER = 'MASTER', "Master’s Degree"
        PHD = 'PHD', "PhD / Doctorate"
        LANGUAGE = 'LANGUAGE', "Language Program"

    class Priority(models.TextChoices):
        NORMAL = 'NORMAL', 'Normal'
        URGENT = 'URGENT', 'Urgent'

    ticket_id = models.CharField(max_length=30, unique=True, db_index=True, help_text='e.g. TCK-1024 or ST-10245')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='tickets')
    study_level = models.CharField(
        max_length=20,
        choices=StudyLevel.choices,
        default=StudyLevel.BACHELOR,
        db_index=True
    )
    study_field = models.CharField(
        max_length=200,
        blank=True,
        default='',
        help_text='Intended Study Field / Major'
    )
    is_research_based = models.BooleanField(
        default=False,
        help_text='Whether the Master/PhD program is research-based'
    )
    university = models.ForeignKey(University, on_delete=models.PROTECT, related_name='tickets')
    program = models.ForeignKey(Program, on_delete=models.PROTECT, related_name='tickets')
    intake = models.CharField(max_length=50, default='September 2026')

    application_status = models.CharField(
        max_length=30,
        choices=ApplicationStatus.choices,
        default=ApplicationStatus.SUBMITTED,
        db_index=True
    )
    registration_status = models.CharField(
        max_length=30,
        choices=RegistrationStatus.choices,
        default=RegistrationStatus.IN_PROGRESS,
        db_index=True
    )
    commission_status = models.CharField(
        max_length=30,
        choices=CommissionStatus.choices,
        default=CommissionStatus.PENDING,
        db_index=True
    )

    commission_amount = models.DecimalField(max_digits=12, decimal_places=2, default=1500.00)
    commission_currency = models.CharField(max_length=10, default='USD')
    
    # URGENCY Tracking Fields
    priority = models.CharField(max_length=15, choices=Priority.choices, default=Priority.NORMAL, db_index=True)
    urgent_reason = models.TextField(blank=True, null=True, help_text='Staff note explaining why immediate processing is required')
    urgent_marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='marked_urgent_tickets'
    )
    urgent_marked_at = models.DateTimeField(blank=True, null=True)

    emgs_progress = models.CharField(max_length=20, default='15%', help_text='0%, 15%, 35%, 70%, 100%')

    class LossReason(models.TextChoices):
        STUDENT_CANCELLED = 'STUDENT_CANCELLED', 'Student Application Cancelled'
        VISA_REJECTED = 'VISA_REJECTED', 'Visa / EMGS Rejection'
        UNI_REJECTED = 'UNI_REJECTED', 'University Rejection'
        STUDENT_WITHDRAWN = 'STUDENT_WITHDRAWN', 'Student Withdrawal'
        OFFER_EXPIRED = 'OFFER_EXPIRED', 'Offer Expired / Not Accepted'
        REGISTRATION_FAILED = 'REGISTRATION_FAILED', 'Failed to Complete Registration'
        FINANCIAL_REASONS = 'FINANCIAL_REASONS', 'Financial / Tuition Inability'
        OTHER = 'OTHER', 'Other Reason'

    loss_reason = models.CharField(
        max_length=30,
        choices=LossReason.choices,
        blank=True,
        null=True,
        db_index=True,
        help_text='Reason for loss/cancellation for revenue loss analytics'
    )

    # Workflow Analytics Timestamps for Precise Stage & SLA Calculation
    submitted_at = models.DateTimeField(blank=True, null=True)
    offer_received_at = models.DateTimeField(blank=True, null=True)
    emgs_approved_at = models.DateTimeField(blank=True, null=True)
    visa_approved_at = models.DateTimeField(blank=True, null=True)
    registered_at = models.DateTimeField(blank=True, null=True, db_index=True)
    commission_eligible_at = models.DateTimeField(blank=True, null=True, db_index=True)
    commission_paid_at = models.DateTimeField(blank=True, null=True, db_index=True)
    last_activity_at = models.DateTimeField(default=timezone.now, db_index=True)

    marketing_employee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='marketing_tickets'
    )
    assigned_employee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tickets'
    )

    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['ticket_id']),
            models.Index(fields=['priority']),
            models.Index(fields=['study_level']),
            models.Index(fields=['registration_status']),
            models.Index(fields=['application_status']),
            models.Index(fields=['commission_status']),
            models.Index(fields=['loss_reason']),
            models.Index(fields=['last_activity_at']),
            models.Index(fields=['marketing_employee', 'created_at']),
            models.Index(fields=['university', 'registration_status']),
        ]

    def __str__(self):
        return f"{self.ticket_id} - {self.student.full_name} ({self.university.name})"

    @classmethod
    def generate_next_ticket_id(cls):
        rand = random.randint(10000, 99999)
        candidate = f"TCK-{rand}"
        while cls.objects.filter(ticket_id=candidate).exists():
            rand = random.randint(10000, 99999)
            candidate = f"TCK-{rand}"
        return candidate

    def save(self, *args, **kwargs):
        if not self.ticket_id:
            self.ticket_id = self.generate_next_ticket_id()
        super().save(*args, **kwargs)

    @property
    def is_urgent(self):
        return self.priority == self.Priority.URGENT

    @property
    def is_registered(self):
        return self.registration_status == self.RegistrationStatus.REGISTERED

    @property
    def is_commission_received(self):
        return self.commission_status == self.CommissionStatus.RECEIVED

    @property
    def registration_status_badge(self):
        mapping = {
            self.RegistrationStatus.PENDING: ('badge-warning', 'Registration Pending'),
            self.RegistrationStatus.IN_PROGRESS: ('badge-info', 'Registration in Progress'),
            self.RegistrationStatus.EMGS_APPLIED: ('badge-indigo', 'EMGS Applied'),
            self.RegistrationStatus.EMGS_APPROVED: ('badge-blue', 'EMGS Approved (VAL)'),
            self.RegistrationStatus.REGISTERED: ('badge-success', 'Registered'),
            self.RegistrationStatus.DEFERRED: ('badge-gray', 'Deferred'),
            self.RegistrationStatus.REJECTED: ('badge-danger', 'Rejected / Cancelled'),
        }
        return mapping.get(self.registration_status, ('badge-gray', self.get_registration_status_display()))

    @property
    def commission_status_badge(self):
        if self.commission_status == self.CommissionStatus.RECEIVED:
            return ('badge-success', 'Commission Received')
        elif self.commission_status == self.CommissionStatus.PENDING:
            return ('badge-warning', 'Commission Pending')
        else:
            return ('badge-danger', 'Commission Cancelled')


class TicketStatusHistory(models.Model):
    ticket = models.ForeignKey(StudentTicket, on_delete=models.CASCADE, related_name='timeline')
    stage = models.CharField(max_length=150)
    status_badge = models.CharField(max_length=50, default='info')
    description = models.TextField(blank=True, null=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='timeline_entries'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.ticket.ticket_id} - {self.stage} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"
