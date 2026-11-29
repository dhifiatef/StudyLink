from django.db import models
from django.conf import settings
from students.models import Student
from universities.models import University

class Commission(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Commission Pending'
        RECEIVED = 'RECEIVED', 'Commission Received'
        CANCELLED = 'CANCELLED', 'Commission Cancelled'

    ticket = models.OneToOneField(
        'registrations.StudentTicket',
        on_delete=models.CASCADE,
        related_name='commission'
    )
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='commissions'
    )
    university = models.ForeignKey(
        University,
        on_delete=models.PROTECT,
        related_name='commissions'
    )
    marketing_employee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='commissions'
    )

    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    currency = models.CharField(max_length=10, default='USD')
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True
    )
    expected_date = models.DateField(blank=True, null=True)
    received_date = models.DateField(blank=True, null=True)
    payment_reference = models.CharField(max_length=100, blank=True, null=True, help_text='Bank TT or University Invoice Ref')
    invoice_number = models.CharField(max_length=100, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['received_date']),
            models.Index(fields=['expected_date']),
            models.Index(fields=['university', 'status']),
            models.Index(fields=['marketing_employee', 'status']),
        ]

    def __str__(self):
        return f"Commission #{self.id} - {self.student.full_name} ({self.currency} {self.amount}) [{self.get_status_display()}]"

    @property
    def is_received(self):
        return self.status == self.Status.RECEIVED

    @property
    def is_pending(self):
        return self.status == self.Status.PENDING

    @property
    def formatted_amount(self):
        return f"{self.currency} {self.amount:,.2f}"

    @property
    def status_badge(self):
        if self.status == self.Status.RECEIVED:
            return ('badge-success', '🟢 Commission Received')
        elif self.status == self.Status.PENDING:
            return ('badge-warning', '🟠 Commission Pending')
        else:
            return ('badge-danger', '🔴 Cancelled')
