from django.db import models

class University(models.Model):
    class InstitutionType(models.TextChoices):
        UNIVERSITY = 'UNIVERSITY', 'University'
        INSTITUTE = 'INSTITUTE', 'Institute'
        COLLEGE = 'COLLEGE', 'College'
        ACADEMY = 'ACADEMY', 'Academy'

    class CommissionType(models.TextChoices):
        PERCENTAGE = 'PERCENTAGE', 'Percentage of Tuition (%)'
        FIXED = 'FIXED', 'Fixed Amount per Student'

    name = models.CharField(max_length=200, unique=True, db_index=True)
    code = models.CharField(max_length=20, unique=True, db_index=True, blank=True, null=True)
    institution_type = models.CharField(max_length=30, choices=InstitutionType.choices, default=InstitutionType.UNIVERSITY)
    country = models.CharField(max_length=100, db_index=True, default='Malaysia')
    city = models.CharField(max_length=100, blank=True, default='Kuala Lumpur')
    address = models.TextField(blank=True, null=True)
    contact_person = models.CharField(max_length=150, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    commission_type = models.CharField(max_length=20, choices=CommissionType.choices, default=CommissionType.PERCENTAGE)
    default_commission_rate = models.DecimalField(max_digits=10, decimal_places=2, default=15.00, help_text='Percentage or fixed value in USD')
    default_currency = models.CharField(max_length=10, default='USD')
    is_active = models.BooleanField(default=True, db_index=True)
    logo = models.ImageField(upload_to='university_logos/', blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Universities & Institutes'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.country})"

    @property
    def active_programs_count(self):
        return self.programs.filter(is_active=True).count()

    @property
    def total_students_count(self):
        return self.tickets.count()


class Program(models.Model):
    class DegreeLevel(models.TextChoices):
        BACHELOR = 'BACHELOR', 'Bachelor Degree'
        MASTER = 'MASTER', 'Master Degree'
        PHD = 'PHD', 'Doctorate / PhD'
        DIPLOMA = 'DIPLOMA', 'Diploma'
        FOUNDATION = 'FOUNDATION', 'Foundation / Pre-U'
        LANGUAGE = 'LANGUAGE', 'Intensive English / Language'
        CERTIFICATE = 'CERTIFICATE', 'Certificate'

    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='programs')
    name = models.CharField(max_length=200, db_index=True)
    code = models.CharField(max_length=50, blank=True, null=True)
    degree_level = models.CharField(max_length=30, choices=DegreeLevel.choices, default=DegreeLevel.BACHELOR)
    duration = models.CharField(max_length=50, default='3 Years', help_text='e.g. 3 Years, 1 Year, 6 Months')
    tuition_fee = models.DecimalField(max_digits=12, decimal_places=2, default=10000.00)
    currency = models.CharField(max_length=10, default='USD')
    intake_months = models.CharField(max_length=150, default='January, May, September', help_text='Comma-separated intake months')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['university', 'name']
        unique_together = ['university', 'name']

    def __str__(self):
        return f"{self.name} - {self.university.name} ({self.get_degree_level_display()})"


class CommissionRule(models.Model):
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='commission_rules')
    program = models.ForeignKey(Program, on_delete=models.SET_NULL, null=True, blank=True, related_name='commission_rules')
    rule_name = models.CharField(max_length=150)
    commission_type = models.CharField(max_length=20, choices=University.CommissionType.choices, default=University.CommissionType.PERCENTAGE)
    rate_or_amount = models.DecimalField(max_digits=10, decimal_places=2)
    condition_description = models.TextField(blank=True, null=True, help_text='Criteria e.g. After 1st semester tuition paid')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.rule_name} ({self.university.name})"
