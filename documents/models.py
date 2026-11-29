import os
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from students.models import Student

def validate_document_file(file):
    max_size = 10 * 1024 * 1024  # 10 MB
    if file.size > max_size:
        raise ValidationError('File size exceeds the maximum limit of 10 MB.')
    ext = os.path.splitext(file.name)[1].lower()
    valid_exts = ['.pdf', '.jpg', '.jpeg', '.png', '.doc', '.docx']
    if ext not in valid_exts:
        raise ValidationError(f'Unsupported file format "{ext}". Allowed formats: PDF, JPG, JPEG, PNG, DOC, DOCX.')

class StudentDocument(models.Model):
    class DocType(models.TextChoices):
        # Basic Required for All
        PERSONAL_PHOTO = 'PERSONAL_PHOTO', 'Personal Photo (White Background)'
        PASSPORT = 'PASSPORT', 'Passport Copy (Data Page & All Pages)'
        
        # High School Documents
        HIGH_SCHOOL_CERT_AR = 'HIGH_SCHOOL_CERT_AR', 'High School Certificate (Arabic Version)'
        HIGH_SCHOOL_CERT_EN = 'HIGH_SCHOOL_CERT_EN', 'High School Certificate (English Translation)'
        HIGH_SCHOOL_TRANSCRIPT_AR = 'HIGH_SCHOOL_TRANSCRIPT_AR', 'High School Transcript (Arabic Version)'
        HIGH_SCHOOL_TRANSCRIPT_EN = 'HIGH_SCHOOL_TRANSCRIPT_EN', 'High School Transcript (English Translation)'
        
        # Bachelor's Degree Documents
        BACHELOR_CERT_AR = 'BACHELOR_CERT_AR', 'Bachelor’s Degree Certificate (Arabic Version)'
        BACHELOR_CERT_EN = 'BACHELOR_CERT_EN', 'Bachelor’s Degree Certificate (English Translation)'
        BACHELOR_TRANSCRIPT_AR = 'BACHELOR_TRANSCRIPT_AR', 'Bachelor’s Degree Transcript (Arabic Version)'
        BACHELOR_TRANSCRIPT_EN = 'BACHELOR_TRANSCRIPT_EN', 'Bachelor’s Degree Transcript (English Translation)'
        
        # Master's Degree Documents
        MASTER_CERT_AR = 'MASTER_CERT_AR', 'Master’s Degree Certificate (Arabic Version)'
        MASTER_CERT_EN = 'MASTER_CERT_EN', 'Master’s Degree Certificate (English Translation)'
        MASTER_TRANSCRIPT_AR = 'MASTER_TRANSCRIPT_AR', 'Master’s Degree Transcript (Arabic Version)'
        MASTER_TRANSCRIPT_EN = 'MASTER_TRANSCRIPT_EN', 'Master’s Degree Transcript (English Translation)'
        
        # Additional / Credentials Documents
        STUDENT_CV = 'STUDENT_CV', 'Student CV (with Contact Details)'
        ENGLISH_TEST = 'ENGLISH_TEST', 'English Language Certificate (IELTS / TOEFL / Equivalent)'
        WORK_EXPERIENCE = 'WORK_EXPERIENCE', 'Work Experience Certificate (Official / English)'
        RECOMMENDATION_LETTER_1 = 'RECOMMENDATION_LETTER_1', 'Academic Recommendation Letter 1'
        RECOMMENDATION_LETTER_2 = 'RECOMMENDATION_LETTER_2', 'Academic Recommendation Letter 2'
        RESEARCH_PROPOSAL = 'RESEARCH_PROPOSAL', 'Research Proposal (English)'
        
        # Administrative Documents
        OFFER_LETTER = 'OFFER_LETTER', 'University Offer Letter (Conditional / Full)'
        PAYMENT_RECEIPT = 'PAYMENT_RECEIPT', 'Tuition / Registration Payment Receipt'
        VISA_EMGS = 'VISA_EMGS', 'EMGS Approval Letter / Visa VAL'
        OTHER = 'OTHER', 'Other Supporting Document'

    # Alias for convenience
    DocumentType = DocType

    class VerificationStatus(models.TextChoices):
        NOT_UPLOADED = 'NOT_UPLOADED', 'Not Uploaded'
        UPLOADED = 'UPLOADED', 'Uploaded'
        UNDER_REVIEW = 'UNDER_REVIEW', 'Under Review'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'
        REQUIRES_REUPLOAD = 'REQUIRES_REUPLOAD', 'Requires Re-upload'

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    ticket = models.ForeignKey(
        'registrations.StudentTicket',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documents'
    )
    document_type = models.CharField(
        max_length=40,
        choices=DocType.choices,
        default=DocType.PASSPORT,
        db_index=True
    )
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='student_documents/%Y/%m/', validators=[validate_document_file])
    file_size_bytes = models.BigIntegerField(default=0)
    
    # Verification Fields
    verification_status = models.CharField(
        max_length=30,
        choices=VerificationStatus.choices,
        default=VerificationStatus.UPLOADED,
        db_index=True
    )
    rejection_reason = models.TextField(
        blank=True,
        null=True,
        help_text='Reason for rejection or instructions for re-upload'
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_documents'
    )
    verified_at = models.DateTimeField(blank=True, null=True)

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='uploaded_documents'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['-uploaded_at']
        indexes = [
            models.Index(fields=['document_type', 'verification_status']),
            models.Index(fields=['student', 'ticket']),
        ]

    def __str__(self):
        return f"{self.get_document_type_display()} - {self.student.full_name}"

    def save(self, *args, **kwargs):
        if self.file and not self.file_size_bytes:
            try:
                self.file_size_bytes = self.file.size
            except Exception:
                pass
        if self.verification_status == self.VerificationStatus.APPROVED:
            self.is_verified = True
        else:
            self.is_verified = False
        super().save(*args, **kwargs)

    @property
    def file_size_display(self):
        if self.file_size_bytes < 1024 * 1024:
            return f"{self.file_size_bytes / 1024:.1f} KB"
        return f"{self.file_size_bytes / (1024 * 1024):.1f} MB"

    @property
    def is_image(self):
        ext = os.path.splitext(self.file.name)[1].lower() if self.file else ''
        return ext in ['.jpg', '.jpeg', '.png']

    @property
    def filename(self):
        return os.path.basename(self.file.name) if self.file else ''

    @property
    def status_badge_class(self):
        mapping = {
            self.VerificationStatus.NOT_UPLOADED: 'badge-gray',
            self.VerificationStatus.UPLOADED: 'badge-info',
            self.VerificationStatus.UNDER_REVIEW: 'badge-warning',
            self.VerificationStatus.APPROVED: 'badge-success',
            self.VerificationStatus.REJECTED: 'badge-danger',
            self.VerificationStatus.REQUIRES_REUPLOAD: 'badge-warning',
        }
        return mapping.get(self.verification_status, 'badge-gray')
