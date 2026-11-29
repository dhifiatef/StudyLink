from django import forms
from .models import StudentTicket, TicketStatusHistory
from students.models import Student
from universities.models import University, Program
from accounts.models import User
from documents.models import validate_document_file, StudentDocument
from documents.services import DOCUMENT_CATALOG, get_study_level_document_specs

class StudentTicketCreateForm(forms.ModelForm):
    # Step 1: Student Selection or Quick Creation
    existing_student = forms.ModelChoiceField(
        queryset=Student.objects.all(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'student_select'})
    )
    new_first_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'}))
    new_last_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'}))
    new_email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'student@example.com'}))
    new_phone = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+60 12-345 6789'}))
    new_passport = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Passport Number'}))
    new_nationality = forms.CharField(required=False, initial='Malaysia', widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Nationality'}))

    # Step 2: Study Level, Intended Major & University Details
    study_level = forms.ChoiceField(
        choices=StudentTicket.StudyLevel.choices,
        initial=StudentTicket.StudyLevel.BACHELOR,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'study_level_select', 'onchange': 'updateDocumentChecklist()'}),
        label='Study Level'
    )
    study_field = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'id': 'study_field_input',
            'placeholder': 'e.g. Computer Science, Artificial Intelligence, Business Administration, Medicine...'
        }),
        label='Intended Study Field / Major'
    )
    is_research_based = forms.BooleanField(
        required=False,
        initial=False,
        widget=forms.CheckboxInput(attrs={'id': 'is_research_based_input', 'onchange': 'updateDocumentChecklist()'}),
        label='This is a Research-Based Postgraduate Program'
    )

    # Priority & Urgency
    is_urgent = forms.BooleanField(required=False, initial=False, widget=forms.CheckboxInput())
    urgent_reason = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-textarea', 'rows': 2, 'placeholder': 'Reason for urgent processing (e.g. visa deadline in 3 days)...'}))

    # Step 3 & 4: Discrete Document Upload Fields (Separate for each required document)
    doc_personal_photo = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.jpg,.jpeg,.png,.pdf'}),
        label='1. Personal Photo (White Background)'
    )
    doc_passport_copy = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='2. Passport Copy (Data Page & All Pages)'
    )
    doc_high_school_cert_ar = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='High School Certificate — Arabic Version'
    )
    doc_high_school_cert_en = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='High School Certificate — English Translation'
    )
    doc_high_school_transcript_ar = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='High School Transcript — Arabic Version'
    )
    doc_high_school_transcript_en = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='High School Transcript — English Translation'
    )
    doc_bachelor_cert_ar = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='Bachelor’s Degree Certificate — Arabic Version'
    )
    doc_bachelor_cert_en = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='Bachelor’s Degree Certificate — English Translation'
    )
    doc_bachelor_transcript_ar = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='Bachelor’s Degree Transcript — Arabic Version'
    )
    doc_bachelor_transcript_en = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='Bachelor’s Degree Transcript — English Translation'
    )
    doc_master_cert_ar = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='Master’s Degree Certificate — Arabic Version'
    )
    doc_master_cert_en = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='Master’s Degree Certificate — English Translation'
    )
    doc_master_transcript_ar = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='Master’s Degree Transcript — Arabic Version'
    )
    doc_master_transcript_en = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='Master’s Degree Transcript — English Translation'
    )
    doc_student_cv = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.doc,.docx'}),
        label='Student CV (with Email & Phone Number)'
    )
    doc_english_cert = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        label='English Language Certificate (IELTS / TOEFL / Equivalent)'
    )
    doc_work_experience = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.jpg,.jpeg,.png,.doc,.docx'}),
        label='Work Experience Certificate (Stamped & Signed in English)'
    )
    doc_recommendation_letter_1 = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.doc,.docx,.jpg'}),
        label='Academic Recommendation Letter 1 (with Referee Details)'
    )
    doc_recommendation_letter_2 = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.doc,.docx,.jpg'}),
        label='Academic Recommendation Letter 2 (with Referee Details)'
    )
    doc_research_proposal = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file', 'accept': '.pdf,.doc,.docx'}),
        label='Research Proposal (in English, related to Intended Field)'
    )
    doc_other_file = forms.FileField(
        required=False,
        validators=[validate_document_file],
        widget=forms.FileInput(attrs={'class': 'form-input-file'}),
        label='Other Supporting Document'
    )
    doc_other_title = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Scholarship Letter / Portfolio'}),
        label='Other Document Title'
    )

    class Meta:
        model = StudentTicket
        fields = [
            'study_level', 'study_field', 'is_research_based',
            'university', 'program', 'intake', 'priority', 'commission_amount',
            'commission_currency', 'assigned_employee', 'notes'
        ]
        widgets = {
            'university': forms.Select(attrs={'class': 'form-select', 'id': 'university_select'}),
            'program': forms.Select(attrs={'class': 'form-select', 'id': 'program_select'}),
            'intake': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. September 2026'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'commission_amount': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
            'commission_currency': forms.TextInput(attrs={'class': 'form-input', 'value': 'USD'}),
            'assigned_employee': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-textarea', 'rows': 3, 'placeholder': 'Program requirements, notes, student preferences...'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        existing_student = cleaned_data.get('existing_student')
        if not existing_student:
            first_name = cleaned_data.get('new_first_name')
            last_name = cleaned_data.get('new_last_name')
            email = cleaned_data.get('new_email')
            phone = cleaned_data.get('new_phone')
            if not (first_name and last_name and email and phone):
                raise forms.ValidationError('Please either select an existing student or fill out all required new student details (First Name, Last Name, Email, and Phone).')
        
        study_level = cleaned_data.get('study_level')
        is_research = cleaned_data.get('is_research_based')
        study_field = cleaned_data.get('study_field')
        
        if not study_field:
            self.add_error('study_field', 'Intended Study Field / Major is required.')

        return cleaned_data


class TicketStatusUpdateForm(forms.Form):
    stage_title = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. University Accepted / Offer Letter Issued'})
    )
    application_status = forms.ChoiceField(
        choices=StudentTicket.ApplicationStatus.choices,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    registration_status = forms.ChoiceField(
        choices=StudentTicket.RegistrationStatus.choices,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    emgs_progress = forms.ChoiceField(
        choices=[('0%', '0% - Not Started'), ('15%', '15% - Documents Submitted'), ('35%', '35% - In Review by EMGS'), ('70%', '70% - Immigration Approval'), ('100%', '100% - VAL Issued / Completed')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    notes = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-textarea', 'rows': 3, 'placeholder': 'Describe status progress, actions taken, or requirements...'}),
        required=False
    )


class MarkUrgentForm(forms.Form):
    urgent_reason = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-textarea',
            'rows': 3,
            'placeholder': 'Write clear reason why this file requires immediate urgent processing (e.g. Visa deadline in 48h, intake closing, student payment made)...'
        }),
        required=True,
        label='Reason for Urgency / Instructions for Staff'
    )


class ReportIssueForm(forms.Form):
    issue_type = forms.ChoiceField(
        choices=[
            ('DOCUMENT_MISSING', 'Missing Document / Rejection'),
            ('EMGS_DELAY', 'EMGS / Visa Delay'),
            ('OFFER_CONDITIONAL', 'Conditional Offer Requirements'),
            ('STUDENT_PAYMENT', 'Student Tuition Payment Issue'),
            ('COMMISSION_DELAY', 'University Commission Issue'),
            ('OTHER', 'Other Remark / Issue')
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    subject = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Short summary of the issue'})
    )
    details = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-textarea', 'rows': 4, 'placeholder': 'Detailed explanation and required action steps...'}),
        required=True
    )
    is_urgent = forms.BooleanField(required=False, initial=False)


class DocumentReviewForm(forms.Form):
    action = forms.ChoiceField(
        choices=[
            ('APPROVE', 'Approve Document'),
            ('REJECT', 'Reject Document'),
            ('REQUEST_REUPLOAD', 'Request Re-upload'),
            ('UNDER_REVIEW', 'Mark Under Review')
        ],
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'review_action_select'})
    )
    rejection_reason = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-textarea',
            'rows': 3,
            'placeholder': 'Explain why the document was rejected or specify requirements for re-upload...'
        }),
        label='Rejection Reason / Instructions'
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-textarea',
            'rows': 2,
            'placeholder': 'Internal reviewer notes (optional)...'
        })
    )
