from django.db import models
from django.conf import settings
from universities.models import University, Program
from students.models import Student

class UniversityCommissionAnalytics(models.Model):
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='commission_analytics')
    period = models.CharField(max_length=20, default='ALL', db_index=True)  # 'ALL' or 'YYYY-MM' or 'Intake'
    total_commissions = models.IntegerField(default=0)
    paid_commissions = models.IntegerField(default=0)
    pending_commissions = models.IntegerField(default=0)
    overdue_commissions = models.IntegerField(default=0)
    average_payout_days = models.FloatField(default=0.0)
    median_payout_days = models.FloatField(default=0.0)
    expected_revenue = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    received_revenue = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    lost_revenue = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-received_revenue', 'average_payout_days']
        unique_together = ('university', 'period')
        indexes = [
            models.Index(fields=['period', 'average_payout_days']),
            models.Index(fields=['period', 'received_revenue']),
        ]

    def __str__(self):
        return f"{self.university.name} ({self.period}) - Avg Payout: {self.average_payout_days:.1f} days"


class RevenueLossAnalytics(models.Model):
    period = models.CharField(max_length=20, default='ALL', db_index=True)
    loss_reason = models.CharField(max_length=50, db_index=True)
    university = models.ForeignKey(University, on_delete=models.SET_NULL, null=True, blank=True)
    consultant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    nationality = models.CharField(max_length=100, blank=True, null=True, db_index=True)
    lost_count = models.IntegerField(default=0)
    lost_revenue_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    loss_percentage = models.FloatField(default=0.0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-lost_revenue_amount']
        indexes = [
            models.Index(fields=['period', 'loss_reason']),
            models.Index(fields=['period', 'lost_revenue_amount']),
        ]

    def __str__(self):
        return f"Loss: {self.loss_reason} ({self.lost_count} apps, ${self.lost_revenue_amount})"


class FunnelStageAnalytics(models.Model):
    stage_key = models.CharField(max_length=50, db_index=True)
    stage_name = models.CharField(max_length=100)
    stage_order = models.IntegerField(default=1, db_index=True)
    period = models.CharField(max_length=20, default='ALL', db_index=True)
    total_entered = models.IntegerField(default=0)
    total_converted = models.IntegerField(default=0)
    total_dropped = models.IntegerField(default=0)
    conversion_rate = models.FloatField(default=0.0)
    drop_off_rate = models.FloatField(default=0.0)
    average_duration_days = models.FloatField(default=0.0)
    median_duration_days = models.FloatField(default=0.0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['stage_order']
        unique_together = ('stage_key', 'period')

    def __str__(self):
        return f"#{self.stage_order} {self.stage_name}: {self.conversion_rate:.1f}% conv ({self.average_duration_days:.1f}d)"


class NationalityAnalytics(models.Model):
    nationality = models.CharField(max_length=100, db_index=True)
    period = models.CharField(max_length=20, default='ALL', db_index=True)
    total_students = models.IntegerField(default=0)
    total_applications = models.IntegerField(default=0)
    registered_count = models.IntegerField(default=0)
    registration_rate = models.FloatField(default=0.0)
    emgs_approved_count = models.IntegerField(default=0)
    visa_approved_count = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    lost_revenue = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-total_students', '-total_revenue']
        unique_together = ('nationality', 'period')

    def __str__(self):
        return f"{self.nationality}: {self.total_students} students, {self.registration_rate:.1f}% reg"


class ProgramAnalytics(models.Model):
    program_name = models.CharField(max_length=200, db_index=True)
    degree_level = models.CharField(max_length=50, default='BACHELOR')
    study_field = models.CharField(max_length=100, default='General')
    period = models.CharField(max_length=20, default='ALL', db_index=True)
    total_applications = models.IntegerField(default=0)
    registered_count = models.IntegerField(default=0)
    conversion_rate = models.FloatField(default=0.0)
    total_revenue = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    lost_revenue = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    avg_processing_days = models.FloatField(default=0.0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-total_applications', '-total_revenue']
        unique_together = ('program_name', 'period')

    def __str__(self):
        return f"{self.program_name}: {self.total_applications} apps ({self.conversion_rate:.1f}% conv)"


class IntakeForecast(models.Model):
    class ConfidenceLevel(models.TextChoices):
        HIGH = 'HIGH', 'High Confidence'
        MEDIUM = 'MEDIUM', 'Medium Confidence'
        LOW = 'LOW', 'Limited Confidence / Insufficient Historical Data'

    intake_name = models.CharField(max_length=100, db_index=True)
    target_intake = models.CharField(max_length=50)
    target_year = models.IntegerField(default=2026)
    projected_applications = models.IntegerField(default=0)
    projected_offers = models.IntegerField(default=0)
    projected_emgs_approvals = models.IntegerField(default=0)
    projected_visa_approvals = models.IntegerField(default=0)
    projected_registrations = models.IntegerField(default=0)
    projected_revenue = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    historical_conversion_rate = models.FloatField(default=0.0)
    confidence_score = models.IntegerField(default=80, help_text='Percentage 0-100%')
    confidence_level = models.CharField(max_length=30, choices=ConfidenceLevel.choices, default=ConfidenceLevel.HIGH)
    forecast_notes = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['target_year', 'intake_name']

    def __str__(self):
        return f"Forecast: {self.intake_name} - {self.projected_registrations} reg (${self.projected_revenue})"


class StagnantAlertRecord(models.Model):
    class AlertPriority(models.TextChoices):
        CRITICAL = 'CRITICAL', 'Critical Alert'
        HIGH = 'HIGH', 'High Priority'
        MEDIUM = 'MEDIUM', 'Medium Priority'
        LOW = 'LOW', 'Low Priority'

    ticket = models.ForeignKey('registrations.StudentTicket', on_delete=models.CASCADE, related_name='stagnant_alerts')
    student_name = models.CharField(max_length=200)
    university_name = models.CharField(max_length=200)
    consultant_name = models.CharField(max_length=200)
    current_stage = models.CharField(max_length=100)
    days_inactive = models.IntegerField(default=14, db_index=True)
    priority = models.CharField(max_length=20, choices=AlertPriority.choices, default=AlertPriority.CRITICAL, db_index=True)
    trigger_reason = models.CharField(max_length=255)
    recommended_action = models.CharField(max_length=255)
    is_resolved = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-priority', '-days_inactive']
        indexes = [
            models.Index(fields=['priority', 'is_resolved']),
            models.Index(fields=['days_inactive']),
        ]

    def __str__(self):
        return f"[{self.get_priority_display()}] {self.ticket.ticket_id} - {self.days_inactive} days ({self.trigger_reason})"
