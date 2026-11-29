from django.utils import timezone
from .models import StudentDocument
from registrations.models import TicketStatusHistory

DOCUMENT_CATALOG = {
    # Basic
    'personal_photo': {
        'type': StudentDocument.DocType.PERSONAL_PHOTO,
        'label': 'Personal Photo',
        'category': 'Basic Documents',
        'badge': 'White Background',
        'description': 'Recent color passport-sized photograph with plain white background (clear face portrait).',
        'field_name': 'doc_personal_photo',
        'levels': ['LANGUAGE', 'BACHELOR', 'MASTER', 'PHD'],
        'is_required_default': True,
    },
    'passport_copy': {
        'type': StudentDocument.DocType.PASSPORT,
        'label': 'Passport Copy',
        'category': 'Basic Documents',
        'badge': 'Data Page & All Pages',
        'description': 'Clear scan of passport information/data page (minimum 18 months validity recommended).',
        'field_name': 'doc_passport_copy',
        'levels': ['LANGUAGE', 'BACHELOR', 'MASTER', 'PHD'],
        'is_required_default': True,
    },

    # High School
    'high_school_cert_ar': {
        'type': StudentDocument.DocType.HIGH_SCHOOL_CERT_AR,
        'label': 'High School Certificate — Arabic Version',
        'category': 'High School Documents',
        'badge': 'Arabic Original',
        'description': 'Original high school leaving certificate / diploma in Arabic.',
        'field_name': 'doc_high_school_cert_ar',
        'levels': ['LANGUAGE', 'BACHELOR', 'MASTER'],
        'is_required_default': True,
    },
    'high_school_cert_en': {
        'type': StudentDocument.DocType.HIGH_SCHOOL_CERT_EN,
        'label': 'High School Certificate — English Translation',
        'category': 'High School Documents',
        'badge': 'English Translation',
        'description': 'Certified official English translation of high school certificate.',
        'field_name': 'doc_high_school_cert_en',
        'levels': ['LANGUAGE', 'BACHELOR', 'MASTER'],
        'is_required_default': True,
    },
    'high_school_transcript_ar': {
        'type': StudentDocument.DocType.HIGH_SCHOOL_TRANSCRIPT_AR,
        'label': 'High School Transcript — Arabic Version',
        'category': 'High School Documents',
        'badge': 'Arabic Original',
        'description': 'Official academic transcript/marks sheet of all secondary school years.',
        'field_name': 'doc_high_school_transcript_ar',
        'levels': ['BACHELOR', 'MASTER'],
        'is_required_default': True,
    },
    'high_school_transcript_en': {
        'type': StudentDocument.DocType.HIGH_SCHOOL_TRANSCRIPT_EN,
        'label': 'High School Transcript — English Translation',
        'category': 'High School Documents',
        'badge': 'English Translation',
        'description': 'Certified official English translation of secondary school transcript.',
        'field_name': 'doc_high_school_transcript_en',
        'levels': ['BACHELOR', 'MASTER'],
        'is_required_default': True,
    },

    # Bachelor Documents
    'bachelor_cert_ar': {
        'type': StudentDocument.DocType.BACHELOR_CERT_AR,
        'label': 'Bachelor’s Degree Certificate — Arabic Version',
        'category': 'Bachelor’s Degree Documents',
        'badge': 'Arabic Original',
        'description': 'Original undergraduate bachelor degree scroll / graduation certificate in Arabic.',
        'field_name': 'doc_bachelor_cert_ar',
        'levels': ['MASTER', 'PHD'],
        'is_required_default': True,
    },
    'bachelor_cert_en': {
        'type': StudentDocument.DocType.BACHELOR_CERT_EN,
        'label': 'Bachelor’s Degree Certificate — English Translation',
        'category': 'Bachelor’s Degree Documents',
        'badge': 'English Translation',
        'description': 'Certified official English translation of bachelor degree certificate.',
        'field_name': 'doc_bachelor_cert_en',
        'levels': ['MASTER', 'PHD'],
        'is_required_default': True,
    },
    'bachelor_transcript_ar': {
        'type': StudentDocument.DocType.BACHELOR_TRANSCRIPT_AR,
        'label': 'Bachelor’s Degree Transcript — Arabic Version',
        'category': 'Bachelor’s Degree Documents',
        'badge': 'Arabic Original',
        'description': 'Complete undergraduate academic transcript showing all semester grades and CGPA.',
        'field_name': 'doc_bachelor_transcript_ar',
        'levels': ['MASTER', 'PHD'],
        'is_required_default': True,
    },
    'bachelor_transcript_en': {
        'type': StudentDocument.DocType.BACHELOR_TRANSCRIPT_EN,
        'label': 'Bachelor’s Degree Transcript — English Translation',
        'category': 'Bachelor’s Degree Documents',
        'badge': 'English Translation',
        'description': 'Certified official English translation of undergraduate academic transcript.',
        'field_name': 'doc_bachelor_transcript_en',
        'levels': ['MASTER', 'PHD'],
        'is_required_default': True,
    },

    # Master Documents
    'master_cert_ar': {
        'type': StudentDocument.DocType.MASTER_CERT_AR,
        'label': 'Master’s Degree Certificate — Arabic Version',
        'category': 'Master’s Degree Documents',
        'badge': 'Arabic Original',
        'description': 'Original postgraduate Master degree scroll / graduation certificate in Arabic.',
        'field_name': 'doc_master_cert_ar',
        'levels': ['PHD'],
        'is_required_default': True,
    },
    'master_cert_en': {
        'type': StudentDocument.DocType.MASTER_CERT_EN,
        'label': 'Master’s Degree Certificate — English Translation',
        'category': 'Master’s Degree Documents',
        'badge': 'English Translation',
        'description': 'Certified official English translation of Master degree certificate.',
        'field_name': 'doc_master_cert_en',
        'levels': ['PHD'],
        'is_required_default': True,
    },
    'master_transcript_ar': {
        'type': StudentDocument.DocType.MASTER_TRANSCRIPT_AR,
        'label': 'Master’s Degree Transcript — Arabic Version',
        'category': 'Master’s Degree Documents',
        'badge': 'Arabic Original',
        'description': 'Complete postgraduate Master academic transcript showing grades and thesis completion.',
        'field_name': 'doc_master_transcript_ar',
        'levels': ['PHD'],
        'is_required_default': True,
    },
    'master_transcript_en': {
        'type': StudentDocument.DocType.MASTER_TRANSCRIPT_EN,
        'label': 'Master’s Degree Transcript — English Translation',
        'category': 'Master’s Degree Documents',
        'badge': 'English Translation',
        'description': 'Certified official English translation of postgraduate Master academic transcript.',
        'field_name': 'doc_master_transcript_en',
        'levels': ['PHD'],
        'is_required_default': True,
    },

    # Additional & Credentials
    'student_cv': {
        'type': StudentDocument.DocType.STUDENT_CV,
        'label': 'Student Curriculum Vitae (CV)',
        'category': 'Additional Documents',
        'badge': 'Contact Details Required',
        'description': 'Comprehensive CV in English. Must include current email address and contact phone number.',
        'field_name': 'doc_student_cv',
        'levels': ['BACHELOR', 'MASTER', 'PHD'],
        'is_required_default': True,
    },
    'english_cert': {
        'type': StudentDocument.DocType.ENGLISH_TEST,
        'label': 'English Language Certificate (IELTS / TOEFL / Equivalent)',
        'category': 'Additional Documents',
        'badge': 'e.g. IELTS 5.5+',
        'description': 'Official score report of IELTS, TOEFL, PTE, or Cambridge English qualification.',
        'field_name': 'doc_english_cert',
        'levels': ['MASTER', 'PHD'],
        'is_required_default': True,
    },
    'work_experience': {
        'type': StudentDocument.DocType.WORK_EXPERIENCE,
        'label': 'Work Experience Certificate',
        'category': 'Additional Documents',
        'badge': 'Officially Stamped / Signed',
        'description': 'Proof of relevant employment/experience on official company letterhead, stamped and signed in English.',
        'field_name': 'doc_work_experience',
        'levels': ['MASTER', 'PHD'],
        'is_required_default': True,
    },
    'recommendation_letter_1': {
        'type': StudentDocument.DocType.RECOMMENDATION_LETTER_1,
        'label': 'Academic Recommendation Letter 1',
        'category': 'Additional Documents',
        'badge': 'Referee 1 Contact Info',
        'description': 'Letter written in English by a university professor/referee, including their academic title, official address, and phone number.',
        'field_name': 'doc_recommendation_letter_1',
        'levels': ['MASTER', 'PHD'],
        'is_required_default': True,
    },
    'recommendation_letter_2': {
        'type': StudentDocument.DocType.RECOMMENDATION_LETTER_2,
        'label': 'Academic Recommendation Letter 2',
        'category': 'Additional Documents',
        'badge': 'Referee 2 Contact Info',
        'description': 'Second letter written in English by an academic referee, with official address and contact phone number.',
        'field_name': 'doc_recommendation_letter_2',
        'levels': ['MASTER', 'PHD'],
        'is_required_default': True,
    },
    'research_proposal': {
        'type': StudentDocument.DocType.RESEARCH_PROPOSAL,
        'label': 'Research Proposal',
        'category': 'Additional Documents',
        'badge': 'Field-Related in English',
        'description': 'Detailed academic proposal (written in English) directly related to the student’s intended study field / major.',
        'field_name': 'doc_research_proposal',
        'levels': ['MASTER', 'PHD'],
        'is_required_default': False,  # True for PhD and Research Master's
    },
}

def get_study_level_document_specs(study_level, is_research_based=False):
    """
    Returns ordered list of document specifications for a given study level.
    """
    level = (study_level or 'BACHELOR').upper()
    specs = []
    
    for key, spec in DOCUMENT_CATALOG.items():
        if level in spec['levels']:
            item = dict(spec)
            item['key'] = key
            # Requirement rule: Research proposal is required for PhD or Research-based Master's
            if key == 'research_proposal':
                item['is_required'] = (level == 'PHD') or (level == 'MASTER' and is_research_based)
            else:
                item['is_required'] = spec['is_required_default']
            specs.append(item)
    return specs


def get_ticket_document_checklist(ticket):
    """
    Builds a full status checklist for a ticket's required and optional documents.
    Maps existing uploaded StudentDocument records to the required catalog.
    """
    study_level = ticket.study_level or 'BACHELOR'
    is_research = ticket.is_research_based
    specs = get_study_level_document_specs(study_level, is_research)
    
    # Existing uploaded docs for this student / ticket
    uploaded_docs = {
        doc.document_type: doc for doc in ticket.student.documents.all()
    }

    checklist = []
    for spec in specs:
        doc_type = spec['type']
        doc_record = uploaded_docs.get(doc_type)
        
        status = doc_record.verification_status if doc_record else StudentDocument.VerificationStatus.NOT_UPLOADED
        rejection_reason = doc_record.rejection_reason if doc_record else ''
        
        checklist.append({
            'key': spec['key'],
            'doc_type': doc_type,
            'label': spec['label'],
            'category': spec['category'],
            'badge': spec['badge'],
            'description': spec['description'],
            'field_name': spec['field_name'],
            'is_required': spec['is_required'],
            'is_uploaded': doc_record is not None,
            'doc_record': doc_record,
            'status': status,
            'status_display': dict(StudentDocument.VerificationStatus.choices).get(status, status),
            'status_badge_class': doc_record.status_badge_class if doc_record else 'badge-gray',
            'rejection_reason': rejection_reason,
            'filename': doc_record.filename if doc_record else '',
            'file_size': doc_record.file_size_display if doc_record else '',
            'uploaded_at': doc_record.uploaded_at if doc_record else None,
            'verified_by': doc_record.verified_by if doc_record else None,
        })
    return checklist


def verify_document(document, action, user, rejection_reason=None, notes=None):
    """
    Approve, Reject, or Request Re-upload for a document.
    """
    if action == 'APPROVE':
        document.verification_status = StudentDocument.VerificationStatus.APPROVED
        document.rejection_reason = None
        document.is_verified = True
    elif action == 'REJECT':
        document.verification_status = StudentDocument.VerificationStatus.REJECTED
        document.rejection_reason = rejection_reason or 'Document rejected by reviewer.'
        document.is_verified = False
    elif action == 'REQUEST_REUPLOAD':
        document.verification_status = StudentDocument.VerificationStatus.REQUIRES_REUPLOAD
        document.rejection_reason = rejection_reason or 'Please re-upload a clearer or updated copy.'
        document.is_verified = False
    elif action == 'UNDER_REVIEW':
        document.verification_status = StudentDocument.VerificationStatus.UNDER_REVIEW
        document.is_verified = False

    document.verified_by = user
    document.verified_at = timezone.now()
    if notes:
        document.notes = notes
    document.save()

    # Record on ticket timeline if ticket is associated
    if document.ticket:
        action_verb = {
            'APPROVE': 'Approved',
            'REJECT': 'Rejected',
            'REQUEST_REUPLOAD': 'Re-upload Requested',
            'UNDER_REVIEW': 'Placed Under Review',
        }.get(action, 'Updated')
        
        desc = f"Document '{document.get_document_type_display()}' was {action_verb.lower()} by {user.display_name}."
        if rejection_reason:
            desc += f" Reason / Instructions: \"{rejection_reason}\""
            
        TicketStatusHistory.objects.create(
            ticket=document.ticket,
            stage=f"Document {action_verb}: {document.title}",
            description=desc,
            author=user,
            status_badge='badge-success' if action == 'APPROVE' else ('badge-danger' if action == 'REJECT' else 'badge-warning')
        )
    return document
