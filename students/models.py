import random
from django.db import models
from django.conf import settings
from django.utils import timezone

class Student(models.Model):
    class Gender(models.TextChoices):
        MALE = 'MALE', 'Male'
        FEMALE = 'FEMALE', 'Female'
        OTHER = 'OTHER', 'Other'

    student_id = models.CharField(max_length=30, unique=True, db_index=True, help_text='Unique identifier e.g. ST-10245')
    first_name = models.CharField(max_length=100, db_index=True)
    last_name = models.CharField(max_length=100, db_index=True)
    email = models.EmailField(db_index=True)
    phone = models.CharField(max_length=30, db_index=True)
    nationality = models.CharField(max_length=100, default='Malaysia', db_index=True)
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(max_length=10, choices=Gender.choices, default=Gender.MALE)
    passport_number = models.CharField(max_length=50, blank=True, null=True, db_index=True)
    passport_expiry = models.DateField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    country_of_residence = models.CharField(max_length=100, blank=True, default='Malaysia')
    emergency_contact_name = models.CharField(max_length=150, blank=True, null=True)
    emergency_contact_phone = models.CharField(max_length=50, blank=True, null=True)
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_students'
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student_id']),
            models.Index(fields=['email']),
            models.Index(fields=['passport_number']),
            models.Index(fields=['first_name', 'last_name']),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.student_id})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @classmethod
    def generate_next_student_id(cls):
        year = timezone.now().year
        rand = random.randint(1000, 9999)
        candidate = f"ST-{year}-{rand}"
        while cls.objects.filter(student_id=candidate).exists():
            rand = random.randint(1000, 9999)
            candidate = f"ST-{year}-{rand}"
        return candidate

    def save(self, *args, **kwargs):
        if not self.student_id:
            self.student_id = self.generate_next_student_id()
        super().save(*args, **kwargs)
