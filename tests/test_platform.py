from datetime import date
from django.test import TestCase, Client
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from accounts.models import User
from universities.models import University, Program
from students.models import Student
from registrations.models import StudentTicket, TicketStatusHistory
from registrations.services import create_ticket_with_timeline, update_ticket_stage
from commissions.models import Commission
from commissions.services import record_commission_received

class StudyLinkPlatformTests(TestCase):
    def setUp(self):
        # 1. Users with distinct roles
        self.super_admin = User.objects.create_superuser(
            username='admin_test',
            email='admin@test.com',
            password='Password123!',
            role=User.Roles.SUPER_ADMIN,
            is_approved=True
        )
        self.manager = User.objects.create_user(
            username='manager_test',
            email='manager@test.com',
            password='Password123!',
            role=User.Roles.MANAGER,
            is_approved=True
        )
        self.marketing_user = User.objects.create_user(
            username='marketing_test',
            email='marketing@test.com',
            password='Password123!',
            role=User.Roles.MARKETING_EMPLOYEE,
            is_approved=True
        )

        # 2. University & Program
        self.university = University.objects.create(
            name='Asia Pacific University (APU)',
            code='APU',
            country='Malaysia',
            city='Kuala Lumpur',
            commission_type='PERCENTAGE',
            default_commission_rate=15.00
        )
        self.program = Program.objects.create(
            university=self.university,
            name='BSc in Software Engineering',
            degree_level='BACHELOR',
            duration='3 Years',
            tuition_fee=10000.00,
            currency='USD'
        )

        # 3. Student
        self.student = Student.objects.create(
            first_name='Ahmed',
            last_name='Mansoor',
            email='ahmed@example.com',
            phone='+60123456789',
            nationality='Saudi Arabia',
            passport_number='N1234567',
            created_by=self.marketing_user
        )

    def test_student_auto_id_generation(self):
        """Verify unique student_id is auto-generated upon creation"""
        self.assertTrue(self.student.student_id.startswith('ST-'))

    def test_ticket_creation_and_commission_sync(self):
        """Verify ticket creation creates timeline step and pending commission record"""
        ticket = create_ticket_with_timeline(
            student=self.student,
            university=self.university,
            program=self.program,
            intake='September 2026',
            marketing_employee=self.marketing_user,
            notes='Initial test application'
        )
        self.assertTrue(ticket.ticket_id.startswith('TCK-'))
        self.assertEqual(ticket.commission_amount, 1500.00)
        self.assertEqual(ticket.commission_status, StudentTicket.CommissionStatus.PENDING)

        # Verify initial timeline entry
        self.assertEqual(ticket.timeline.count(), 1)
        self.assertEqual(ticket.timeline.first().stage, 'Student Ticket Created')

        # Verify commission record exists
        commission = getattr(ticket, 'commission', None)
        self.assertIsNotNone(commission)
        self.assertEqual(commission.status, Commission.Status.PENDING)
        self.assertEqual(commission.amount, 1500.00)

    def test_ticket_status_update_timeline(self):
        """Verify status updates append chronological timeline steps"""
        ticket = create_ticket_with_timeline(
            student=self.student,
            university=self.university,
            program=self.program,
            intake='September 2026',
            marketing_employee=self.marketing_user
        )
        
        update_ticket_stage(
            ticket=ticket,
            stage_name='Student Registered',
            new_reg_status=StudentTicket.RegistrationStatus.REGISTERED,
            user=self.manager
        )
        ticket.refresh_from_db()
        self.assertEqual(ticket.registration_status, StudentTicket.RegistrationStatus.REGISTERED)
        self.assertEqual(ticket.timeline.count(), 2)
        self.assertEqual(ticket.timeline.last().stage, 'Student Registered')

    def test_commission_received_workflow(self):
        """Verify recording commission marks status received and logs timeline"""
        ticket = create_ticket_with_timeline(
            student=self.student,
            university=self.university,
            program=self.program,
            intake='September 2026',
            marketing_employee=self.marketing_user
        )
        commission = ticket.commission
        
        record_commission_received(
            commission=commission,
            received_date=date(2026, 9, 1),
            payment_reference='TT-APU-9901',
            notes='Payment cleared in Maybank',
            user=self.super_admin
        )
        commission.refresh_from_db()
        ticket.refresh_from_db()

        self.assertEqual(commission.status, Commission.Status.RECEIVED)
        self.assertEqual(ticket.commission_status, StudentTicket.CommissionStatus.RECEIVED)
        self.assertTrue(ticket.is_commission_received)
        self.assertEqual(commission.payment_reference, 'TT-APU-9901')

        timeline_stages = list(ticket.timeline.values_list('stage', flat=True))
        self.assertIn('Commission Received', timeline_stages)

    def test_role_based_access_control(self):
        """Verify Super Admin console is inaccessible to regular marketing employees"""
        client = Client()
        
        client.force_login(self.marketing_user)
        response = client.get(reverse('accounts:team_management'))
        self.assertEqual(response.status_code, 302)

        client.force_login(self.super_admin)
        response = client.get(reverse('accounts:team_management'))
        self.assertEqual(response.status_code, 200)

    def test_report_export_csv_and_excel(self):
        """Verify CSV and Excel exports return correct headers and HTTP attachment"""
        client = Client()
        client.force_login(self.super_admin)

        res_csv = client.get(reverse('reports:report_center') + '?report_type=TICKETS&export=csv')
        self.assertEqual(res_csv.status_code, 200)
        self.assertEqual(res_csv['Content-Type'], 'text/csv')

        res_excel = client.get(reverse('reports:report_center') + '?report_type=COMMISSIONS&export=excel')
        self.assertEqual(res_excel.status_code, 200)
        self.assertIn('spreadsheetml', res_excel['Content-Type'])

    def test_signup_creates_account_and_allows_login(self):
        """Verify signup creates user in database and allows signing in immediately"""
        client = Client()

        response = client.post(reverse('accounts:register'), {
            'username': 'new_staff_member',
            'first_name': 'Sara',
            'last_name': 'Recruiter',
            'email': 'sara.recruiter@studylink.com',
            'phone': '+601199887766',
            'role': User.Roles.MARKETING_EMPLOYEE,
            'department': 'Marketing',
            'password': 'Password123!',
            'confirm_password': 'Password123!',
        })
        self.assertEqual(response.status_code, 302)

        user = User.objects.get(username='new_staff_member')
        self.assertTrue(user.is_active)
        self.assertEqual(user.email, 'sara.recruiter@studylink.com')

        client.logout()
        login_res = client.post(reverse('accounts:login'), {
            'username_or_email': 'new_staff_member',
            'password': 'Password123!',
        })
        self.assertEqual(login_res.status_code, 302)

    def test_urgent_flag_and_staff_note_workflow(self):
        """Verify staff can mark a ticket as urgent with a note, creating timeline entry and alerting team"""
        client = Client()
        client.force_login(self.marketing_user)

        ticket = create_ticket_with_timeline(
            student=self.student,
            university=self.university,
            program=self.program,
            intake='September 2026',
            marketing_employee=self.marketing_user
        )
        self.assertFalse(ticket.is_urgent)

        response = client.post(reverse('registrations:toggle_urgency', kwargs={'pk': ticket.pk}), {
            'action_type': 'MARK_URGENT',
            'urgent_reason': 'Student VISA deadline expires in 48 hours - needs immediate VAL processing!'
        })
        self.assertEqual(response.status_code, 302)

        ticket.refresh_from_db()
        self.assertTrue(ticket.is_urgent)
        self.assertEqual(ticket.priority, StudentTicket.Priority.URGENT)
        self.assertIn('VISA deadline expires in 48 hours', ticket.urgent_reason)
        self.assertEqual(ticket.urgent_marked_by, self.marketing_user)
        self.assertIsNotNone(ticket.urgent_marked_at)

        timeline_entry = ticket.timeline.last()
        self.assertIn('URGENT', timeline_entry.stage)
        self.assertIn('VISA deadline expires in 48 hours', timeline_entry.description)
        self.assertEqual(timeline_entry.author, self.marketing_user)

        clear_res = client.post(reverse('registrations:toggle_urgency', kwargs={'pk': ticket.pk}), {
            'action_type': 'CLEAR_URGENT'
        })
        self.assertEqual(clear_res.status_code, 302)

        ticket.refresh_from_db()
        self.assertFalse(ticket.is_urgent)
        self.assertEqual(ticket.priority, StudentTicket.Priority.NORMAL)

    def test_ticket_creation_with_documents(self):
        """Verify student ticket creation with direct file uploads saves documents and links them"""
        client = Client()
        client.force_login(self.marketing_user)

        passport_file = SimpleUploadedFile("passport.pdf", b"%PDF-1.4 dummy passport content", content_type="application/pdf")
        cert_file = SimpleUploadedFile("transcript.pdf", b"%PDF-1.4 dummy transcript content", content_type="application/pdf")

        response = client.post(reverse('registrations:ticket_create'), {
            'new_first_name': 'Tariq',
            'new_last_name': 'Ali',
            'new_email': 'tariq.ali@example.com',
            'new_phone': '+60188776655',
            'new_passport': 'A9876543',
            'new_nationality': 'Jordan',
            'study_level': 'BACHELOR',
            'study_field': 'Software Engineering',
            'university': self.university.pk,
            'program': self.program.pk,
            'intake': 'October 2026',
            'priority': StudentTicket.Priority.NORMAL,
            'commission_amount': '1500.00',
            'commission_currency': 'USD',
            'doc_passport_copy': passport_file,
            'doc_high_school_cert_ar': cert_file,
        })
        self.assertEqual(response.status_code, 302)

        student = Student.objects.get(email='tariq.ali@example.com')
        ticket = student.tickets.first()
        self.assertIsNotNone(ticket)

        # Verify documents were saved and linked to both student and ticket
        docs = student.documents.all()
        self.assertEqual(docs.count(), 2)
        doc_types = list(docs.values_list('document_type', flat=True))
        self.assertIn('PASSPORT', doc_types)
        self.assertIn('HIGH_SCHOOL_CERT_AR', doc_types)

        # Verify document upload was recorded in ticket timeline
        timeline_stages = list(ticket.timeline.values_list('stage', flat=True))
        self.assertTrue(any('Document(s) Uploaded' in stage for stage in timeline_stages))

    def test_sidebar_navigation_rbac(self):
        """Verify Commissions and Intelligence & Tools (Analytics & BI) are hidden for Marketing & Reg staff, but visible for Manager"""
        client = Client()

        reg_user = User.objects.create_user(
            username='reg_test',
            email='reg@test.com',
            password='Password123!',
            role=User.Roles.REGISTRATION_STAFF,
            is_approved=True
        )

        # 1. Marketing Employee: Commissions & Analytics must be hidden
        client.force_login(self.marketing_user)
        res_mkt = client.get(reverse('dashboard:index'))
        self.assertEqual(res_mkt.status_code, 200)
        self.assertContains(res_mkt, 'Registration Tickets')
        self.assertContains(res_mkt, 'Students')
        self.assertContains(res_mkt, 'Universities & Inst.')
        self.assertNotContains(res_mkt, '<span>Commissions</span>')
        self.assertNotContains(res_mkt, 'Intelligence & Tools')
        self.assertNotContains(res_mkt, '<span>Analytics & BI</span>')

        # 2. Registration Staff: Commissions & Analytics must be hidden
        client.force_login(reg_user)
        res_reg = client.get(reverse('dashboard:index'))
        self.assertEqual(res_reg.status_code, 200)
        self.assertContains(res_reg, 'Registration Tickets')
        self.assertNotContains(res_reg, '<span>Commissions</span>')
        self.assertNotContains(res_reg, 'Intelligence & Tools')
        self.assertNotContains(res_reg, '<span>Analytics & BI</span>')

        # 3. Manager: Commissions & Analytics must be visible
        client.force_login(self.manager)
        res_mgr = client.get(reverse('dashboard:index'))
        self.assertEqual(res_mgr.status_code, 200)
        self.assertContains(res_mgr, '<span>Commissions</span>')
        self.assertContains(res_mgr, 'Intelligence & Tools')
        self.assertContains(res_mgr, '<span>Analytics & BI</span>')
        self.assertContains(res_mgr, '<span>Export Reports</span>')
        self.assertContains(res_mgr, '<span>Team Management</span>')
        self.assertContains(res_mgr, '<span>Activity Audit Logs</span>')

    def test_study_level_document_specifications(self):
        """Verify dynamic document specification generator returns appropriate documents for each study level"""
        from documents.services import get_study_level_document_specs
        from documents.models import StudentDocument

        # 1. Language Program: Must contain only Photo, Passport, High School Cert Arabic/English
        lang_specs = get_study_level_document_specs('LANGUAGE')
        lang_types = [s['type'] for s in lang_specs]
        self.assertIn(StudentDocument.DocType.PERSONAL_PHOTO, lang_types)
        self.assertIn(StudentDocument.DocType.PASSPORT, lang_types)
        self.assertIn(StudentDocument.DocType.HIGH_SCHOOL_CERT_AR, lang_types)
        self.assertIn(StudentDocument.DocType.HIGH_SCHOOL_CERT_EN, lang_types)
        self.assertNotIn(StudentDocument.DocType.BACHELOR_CERT_AR, lang_types)
        self.assertNotIn(StudentDocument.DocType.MASTER_CERT_AR, lang_types)
        self.assertNotIn(StudentDocument.DocType.RESEARCH_PROPOSAL, lang_types)

        # 2. Bachelor Degree: Must contain High School Certs & Transcripts + CV
        bach_specs = get_study_level_document_specs('BACHELOR')
        bach_types = [s['type'] for s in bach_specs]
        self.assertIn(StudentDocument.DocType.HIGH_SCHOOL_TRANSCRIPT_AR, bach_types)
        self.assertIn(StudentDocument.DocType.HIGH_SCHOOL_TRANSCRIPT_EN, bach_types)
        self.assertIn(StudentDocument.DocType.STUDENT_CV, bach_types)
        self.assertNotIn(StudentDocument.DocType.BACHELOR_CERT_AR, bach_types)

        # 3. Master Degree: Must contain Bachelor docs, English, CV, Work Exp, Recommendations
        master_specs = get_study_level_document_specs('MASTER', is_research_based=True)
        master_types = [s['type'] for s in master_specs]
        self.assertIn(StudentDocument.DocType.BACHELOR_CERT_AR, master_types)
        self.assertIn(StudentDocument.DocType.BACHELOR_TRANSCRIPT_EN, master_types)
        self.assertIn(StudentDocument.DocType.ENGLISH_TEST, master_types)
        self.assertIn(StudentDocument.DocType.WORK_EXPERIENCE, master_types)
        self.assertIn(StudentDocument.DocType.RECOMMENDATION_LETTER_1, master_types)
        self.assertIn(StudentDocument.DocType.RECOMMENDATION_LETTER_2, master_types)
        self.assertIn(StudentDocument.DocType.RESEARCH_PROPOSAL, master_types)
        self.assertNotIn(StudentDocument.DocType.MASTER_CERT_AR, master_types)

        # 4. PhD Degree: Must contain Bachelor and Master docs, Research Proposal
        phd_specs = get_study_level_document_specs('PHD')
        phd_types = [s['type'] for s in phd_specs]
        self.assertIn(StudentDocument.DocType.BACHELOR_CERT_AR, phd_types)
        self.assertIn(StudentDocument.DocType.MASTER_CERT_AR, phd_types)
        self.assertIn(StudentDocument.DocType.MASTER_TRANSCRIPT_EN, phd_types)
        self.assertIn(StudentDocument.DocType.RESEARCH_PROPOSAL, phd_types)
        self.assertNotIn(StudentDocument.DocType.HIGH_SCHOOL_CERT_AR, phd_types)

    def test_dynamic_document_application_and_verification_workflow(self):
        """Verify dynamic ticket creation, discrete uploads, admin rejection with reason, and replacement"""
        from documents.models import StudentDocument
        from documents.services import get_ticket_document_checklist

        client = Client()
        client.force_login(self.marketing_user)

        photo_file = SimpleUploadedFile("photo.jpg", b"dummy photo binary content", content_type="image/jpeg")
        passport_file = SimpleUploadedFile("passport.pdf", b"%PDF-1.4 dummy passport", content_type="application/pdf")
        bachelor_cert = SimpleUploadedFile("bach_cert_ar.pdf", b"%PDF-1.4 dummy cert", content_type="application/pdf")
        cv_file = SimpleUploadedFile("cv.pdf", b"%PDF-1.4 dummy cv with phone & email", content_type="application/pdf")

        # 1. Post new application for Master's Degree
        response = client.post(reverse('registrations:ticket_create'), {
            'new_first_name': 'Zaid',
            'new_last_name': 'Kareem',
            'new_email': 'zaid.kareem@example.com',
            'new_phone': '+601122334455',
            'new_passport': 'B1234998',
            'new_nationality': 'Egypt',
            'study_level': 'MASTER',
            'study_field': 'Artificial Intelligence & Robotics',
            'is_research_based': True,
            'university': self.university.pk,
            'program': self.program.pk,
            'intake': 'September 2026',
            'priority': StudentTicket.Priority.NORMAL,
            'commission_amount': '1800.00',
            'commission_currency': 'USD',
            'doc_personal_photo': photo_file,
            'doc_passport_copy': passport_file,
            'doc_bachelor_cert_ar': bachelor_cert,
            'doc_student_cv': cv_file,
        })
        self.assertEqual(response.status_code, 302)

        student = Student.objects.get(email='zaid.kareem@example.com')
        ticket = student.tickets.first()
        self.assertEqual(ticket.study_level, 'MASTER')
        self.assertEqual(ticket.study_field, 'Artificial Intelligence & Robotics')
        self.assertTrue(ticket.is_research_based)

        # 2. Check uploaded documents
        docs = student.documents.all()
        self.assertEqual(docs.count(), 4)

        # 3. Check document checklist
        checklist = get_ticket_document_checklist(ticket)
        uploaded_items = [item for item in checklist if item['is_uploaded']]
        self.assertEqual(len(uploaded_items), 4)

        # 4. Admin Rejection Workflow with Reason
        bach_doc = student.documents.get(document_type=StudentDocument.DocType.BACHELOR_CERT_AR)
        client.force_login(self.manager)
        
        reject_response = client.post(reverse('documents:verify_action', kwargs={'pk': bach_doc.pk}), {
            'action': 'REJECT',
            'rejection_reason': 'The document is unclear. Please upload a clearer copy.',
            'notes': 'Resolution too low to read graduation seal'
        })
        self.assertEqual(reject_response.status_code, 302)

        bach_doc.refresh_from_db()
        self.assertEqual(bach_doc.verification_status, StudentDocument.VerificationStatus.REJECTED)
        self.assertEqual(bach_doc.rejection_reason, 'The document is unclear. Please upload a clearer copy.')
        self.assertEqual(bach_doc.verified_by, self.manager)

        # 5. Verify rejection banner and reason appears in ticket_detail view
        detail_res = client.get(reverse('registrations:ticket_detail', kwargs={'pk': ticket.pk}))
        self.assertContains(detail_res, 'Document Rejected: Bachelor’s Degree Certificate — Arabic Version')
        self.assertContains(detail_res, 'The document is unclear. Please upload a clearer copy.')

        # 6. Student / Staff Re-upload / Replacement Workflow
        replacement_file = SimpleUploadedFile("clean_bach_cert.pdf", b"%PDF-1.4 high-res clear bachelor cert", content_type="application/pdf")
        replace_response = client.post(reverse('documents:replace', kwargs={'pk': bach_doc.pk}), {
            'file': replacement_file
        })
        self.assertEqual(replace_response.status_code, 302)

        bach_doc.refresh_from_db()
        self.assertEqual(bach_doc.verification_status, StudentDocument.VerificationStatus.UPLOADED)
        self.assertIsNone(bach_doc.rejection_reason)

        # 7. Final Approval
        approve_response = client.post(reverse('documents:verify_action', kwargs={'pk': bach_doc.pk}), {
            'action': 'APPROVE',
            'rejection_reason': '',
            'notes': 'Verified clean high resolution copy.'
        })
        self.assertEqual(approve_response.status_code, 302)

        bach_doc.refresh_from_db()
        self.assertEqual(bach_doc.verification_status, StudentDocument.VerificationStatus.APPROVED)
        self.assertTrue(bach_doc.is_verified)
