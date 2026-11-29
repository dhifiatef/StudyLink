import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User
from universities.models import University, Program, CommissionRule
from students.models import Student
from registrations.models import StudentTicket, TicketStatusHistory
from registrations.services import create_ticket_with_timeline, update_ticket_stage
from commissions.models import Commission
from commissions.services import record_commission_received
from documents.models import StudentDocument
from notifications.models import Notification
from activity_logs.models import ActivityLog

class Command(BaseCommand):
    help = 'Seeds realistic production-grade demo data for Study Link Agency'

    def handle(self, *args, **options):
        self.stdout.write('Starting demo data generation for Study Link Agency...')

        # 1. Create Users
        admin_user, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@studylink.com',
                'first_name': 'Atef',
                'last_name': 'Dhifi',
                'role': User.Roles.SUPER_ADMIN,
                'job_title': 'Director / Super Admin',
                'department': 'Executive Management',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        admin_user.set_password('Admin@123456')
        admin_user.save()

        manager_user, _ = User.objects.get_or_create(
            username='sarah.manager',
            defaults={
                'email': 'sarah.manager@studylink.com',
                'first_name': 'Sarah',
                'last_name': 'Jenkins',
                'role': User.Roles.MANAGER,
                'job_title': 'Operations Manager',
                'department': 'Student Recruitment',
                'is_staff': True,
            }
        )
        manager_user.set_password('Manager@123456')
        manager_user.save()

        # Marketing Employees
        mkt1, _ = User.objects.get_or_create(
            username='ahmed.mkt',
            defaults={
                'email': 'ahmed.mkt@studylink.com',
                'first_name': 'Ahmed',
                'last_name': 'Mansoor',
                'role': User.Roles.MARKETING_EMPLOYEE,
                'job_title': 'Senior Education Consultant',
                'department': 'Marketing & Recruitment',
                'phone': '+60 11-2345 6789'
            }
        )
        mkt1.set_password('Market@123456')
        mkt1.save()

        mkt2, _ = User.objects.get_or_create(
            username='sara.mkt',
            defaults={
                'email': 'sara.mkt@studylink.com',
                'first_name': 'Sara',
                'last_name': 'Tan',
                'role': User.Roles.MARKETING_EMPLOYEE,
                'job_title': 'International Recruitment Advisor',
                'department': 'Marketing & Recruitment',
                'phone': '+60 12-8876 5432'
            }
        )
        mkt2.set_password('Market@123456')
        mkt2.save()

        mkt3, _ = User.objects.get_or_create(
            username='john.mkt',
            defaults={
                'email': 'john.mkt@studylink.com',
                'first_name': 'John',
                'last_name': 'O’Connor',
                'role': User.Roles.MARKETING_EMPLOYEE,
                'job_title': 'Education Consultant',
                'department': 'Marketing & Recruitment',
                'phone': '+60 17-9912 3456'
            }
        )
        mkt3.set_password('Market@123456')
        mkt3.save()

        reg_staff, _ = User.objects.get_or_create(
            username='reg.staff',
            defaults={
                'email': 'operations@studylink.com',
                'first_name': 'Nadia',
                'last_name': 'Zulkifli',
                'role': User.Roles.REGISTRATION_STAFF,
                'job_title': 'Visa & Registration Officer',
                'department': 'Admissions & EMGS',
                'phone': '+60 19-3322 1100'
            }
        )
        reg_staff.set_password('Staff@123456')
        reg_staff.save()

        self.stdout.write(self.style.SUCCESS('Users created.'))

        # 2. Create Universities & Programs
        unis_data = [
            {
                'name': 'Asia Pacific University of Technology & Innovation (APU)',
                'code': 'APU',
                'country': 'Malaysia',
                'city': 'Kuala Lumpur',
                'contact_person': 'Ms. Karen Lee',
                'email': 'international@apu.edu.my',
                'phone': '+60 3-8996 1000',
                'website': 'https://www.apu.edu.my',
                'commission_type': 'PERCENTAGE',
                'default_commission_rate': 15.00,
                'programs': [
                    ('BSc (Hons) in Software Engineering', 'BACHELOR', '3 Years', 12500.00),
                    ('BSc (Hons) in Computer Science (Cyber Security)', 'BACHELOR', '3 Years', 13000.00),
                    ('Master of Science in Data Science and AI', 'MASTER', '1.5 Years', 14000.00),
                    ('Diploma in Information & Communication Technology', 'DIPLOMA', '2 Years', 8500.00),
                ]
            },
            {
                'name': 'Sunway University',
                'code': 'SUNWAY',
                'country': 'Malaysia',
                'city': 'Subang Jaya',
                'contact_person': 'Dr. Marcus Wong',
                'email': 'admissions@sunway.edu.my',
                'phone': '+60 3-7491 8622',
                'website': 'https://sunwayuniversity.edu.my',
                'commission_type': 'PERCENTAGE',
                'default_commission_rate': 18.00,
                'programs': [
                    ('BSc (Hons) in Business Management', 'BACHELOR', '3 Years', 15000.00),
                    ('Master of Business Administration (MBA)', 'MASTER', '1 Year', 18000.00),
                    ('BSc (Hons) in Financial Technology (FinTech)', 'BACHELOR', '3 Years', 16000.00),
                ]
            },
            {
                'name': 'Taylor’s University',
                'code': 'TAYLORS',
                'country': 'Malaysia',
                'city': 'Subang Jaya',
                'contact_person': 'Mr. David Fernandez',
                'email': 'partners@taylors.edu.my',
                'phone': '+60 3-5629 5000',
                'website': 'https://university.taylors.edu.my',
                'commission_type': 'PERCENTAGE',
                'default_commission_rate': 17.50,
                'programs': [
                    ('Bachelor of Computer Science (Hons)', 'BACHELOR', '3 Years', 14500.00),
                    ('Bachelor of International Hospitality Management', 'BACHELOR', '3 Years', 16500.00),
                    ('Foundation in Science and Technology', 'DIPLOMA', '1 Year', 7500.00),
                ]
            },
            {
                'name': 'UCSI University',
                'code': 'UCSI',
                'country': 'Malaysia',
                'city': 'Kuala Lumpur',
                'contact_person': 'Ms. Cindy Chew',
                'email': 'recruitment@ucsiuniversity.edu.my',
                'phone': '+60 3-9101 8880',
                'website': 'https://www.ucsiuniversity.edu.my',
                'commission_type': 'FIXED',
                'default_commission_rate': 1800.00,
                'programs': [
                    ('Doctor of Philosophy (PhD) in Engineering', 'PHD', '3 Years', 20000.00),
                    ('Bachelor of Pharmacy (Hons)', 'BACHELOR', '4 Years', 22000.00),
                    ('Intensive English Language Program', 'LANGUAGE', '6 Months', 3500.00),
                ]
            },
            {
                'name': 'INTI International University & Colleges',
                'code': 'INTI',
                'country': 'Malaysia',
                'city': 'Nilai, Negeri Sembilan',
                'contact_person': 'Mr. Raymond Tan',
                'email': 'international.agents@newinti.edu.my',
                'phone': '+60 6-798 2000',
                'website': 'https://newinti.edu.my',
                'commission_type': 'PERCENTAGE',
                'default_commission_rate': 16.00,
                'programs': [
                    ('Bachelor of Information Technology (Hons)', 'BACHELOR', '3 Years', 11000.00),
                    ('Bachelor of Mass Communication', 'BACHELOR', '3 Years', 11500.00),
                ]
            }
        ]

        created_unis = []
        created_programs = []

        for ud in unis_data:
            progs_data = ud.pop('programs')
            uni, _ = University.objects.get_or_create(code=ud['code'], defaults=ud)
            created_unis.append(uni)
            for pname, dlevel, dur, fee in progs_data:
                prog, _ = Program.objects.get_or_create(
                    university=uni,
                    name=pname,
                    defaults={
                        'degree_level': dlevel,
                        'duration': dur,
                        'tuition_fee': fee,
                        'currency': 'USD',
                        'intake_months': 'January, May, September'
                    }
                )
                created_programs.append(prog)

        self.stdout.write(self.style.SUCCESS(f'{len(created_unis)} universities and {len(created_programs)} programs created.'))

        # 3. Create Students & Tickets
        students_info = [
            ('ST-2026-1024', 'Mohamed', 'Al-Rashid', 'mohamed.rashid@gmail.com', '+966 50 123 4567', 'Saudi Arabia', 'N98765432', mkt1),
            ('ST-2026-1025', 'Ziyad', 'El-Sayed', 'ziyad.elsayed@hotmail.com', '+20 10 9876 5432', 'Egypt', 'A12876540', mkt1),
            ('ST-2026-1026', 'Aisha', 'Al-Hassan', 'aisha.hassan@yahoo.com', '+971 55 234 5678', 'UAE', 'U88776655', mkt2),
            ('ST-2026-1027', 'Chen', 'Wei', 'chen.wei2026@163.com', '+86 138 0013 8000', 'China', 'E44556677', mkt2),
            ('ST-2026-1028', 'Rahul', 'Sharma', 'rahul.sharma@outlook.com', '+91 98765 43210', 'India', 'Z99112233', mkt3),
            ('ST-2026-1029', 'Fatima', 'Al-Ansari', 'fatima.ansari@gmail.com', '+974 33 445 566', 'Qatar', 'Q11223344', mkt1),
            ('ST-2026-1030', 'Omer', 'Kaya', 'omer.kaya@gmail.com', '+90 532 111 2233', 'Turkey', 'T77889900', mkt3),
            ('ST-2026-1031', 'Li', 'Na', 'lina.student@foxmail.com', '+86 139 1234 5678', 'China', 'E55667788', mkt2),
            ('ST-2026-1032', 'Tariq', 'Mahmoud', 'tariq.m@gmail.com', '+962 79 555 4433', 'Jordan', 'J66778899', mkt1),
            ('ST-2026-1033', 'Priya', 'Patel', 'priya.patel@gmail.com', '+91 99887 76655', 'India', 'Z44332211', mkt3),
            ('ST-2026-1034', 'Hassan', 'Farooq', 'hassan.farooq@gmail.com', '+92 300 1234567', 'Pakistan', 'P88776611', mkt2),
            ('ST-2026-1035', 'Nour', 'El-Khatib', 'nour.khatib@gmail.com', '+961 3 123 456', 'Lebanon', 'L55443322', mkt1),
            ('ST-2026-1036', 'Yousef', 'Al-Mansour', 'yousef.mansour@gmail.com', '+213 55 123 9988', 'Algeria', 'DZ778899', mkt1),
            ('ST-2026-1037', 'Batyr', 'Nurzhan', 'batyr.nurzhan@mail.kz', '+7 701 555 4433', 'Kazakhstan', 'KZ112233', mkt3),
            ('ST-2026-1038', 'Bilal', 'Bouazizi', 'bilal.bouazizi@gmail.com', '+216 98 123 456', 'Tunisia', 'TN445566', mkt1),
        ]

        ticket_scenarios = [
            # 1. Registered + Commission Received (Green)
            {
                'app_status': StudentTicket.ApplicationStatus.ACCEPTED,
                'reg_status': StudentTicket.RegistrationStatus.REGISTERED,
                'comm_status': StudentTicket.CommissionStatus.RECEIVED,
                'study_level': StudentTicket.StudyLevel.BACHELOR,
                'emgs': '100%',
                'priority': StudentTicket.Priority.NORMAL,
                'days_ago': 45,
                'payout_days': 28,
                'stages': [
                    ('Application Created', 'Student initiated application with verified passport copy.'),
                    ('Application Submitted', 'Submitted full application dossier to university admissions.'),
                    ('University Accepted', 'Full Unconditional Offer Letter issued by University.'),
                    ('EMGS Approved', 'EMGS VAL (Visa Approval Letter) 100% issued by Malaysian Immigration.'),
                    ('Student Registered', 'Student arrived on campus, completed medical check & enrolled into classes.'),
                    ('Commission Received', 'University paid recruitment commission of USD 1,875.00 via Bank TT.'),
                ],
                'comm_ref': 'TT-APU-2026-901',
                'comm_days_ago': 5
            },
            # 2. Registered + Commission Pending (Orange)
            {
                'app_status': StudentTicket.ApplicationStatus.ACCEPTED,
                'reg_status': StudentTicket.RegistrationStatus.REGISTERED,
                'comm_status': StudentTicket.CommissionStatus.PENDING,
                'study_level': StudentTicket.StudyLevel.MASTER,
                'emgs': '100%',
                'priority': StudentTicket.Priority.NORMAL,
                'days_ago': 30,
                'payout_days': None,
                'stages': [
                    ('Application Created', 'Student created by agent.'),
                    ('Application Submitted', 'Application received by Sunway Admissions.'),
                    ('University Accepted', 'Offer issued and accepted by student.'),
                    ('EMGS Approved', 'Visa approved (100% VAL issued).'),
                    ('Student Registered', 'Student registered for September 2026 intake.'),
                ],
                'comm_ref': None,
                'comm_days_ago': None
            },
            # 3. Registration in Progress + EMGS 70% (Blue)
            {
                'app_status': StudentTicket.ApplicationStatus.ACCEPTED,
                'reg_status': StudentTicket.RegistrationStatus.EMGS_APPLIED,
                'comm_status': StudentTicket.CommissionStatus.PENDING,
                'study_level': StudentTicket.StudyLevel.BACHELOR,
                'emgs': '70%',
                'priority': StudentTicket.Priority.URGENT,
                'days_ago': 20,
                'payout_days': None,
                'stages': [
                    ('Application Created', 'Urgent intake processing required.'),
                    ('Application Submitted', 'Submitted to Taylor’s University.'),
                    ('University Accepted', 'Offer letter issued.'),
                    ('EMGS Stage Updated', 'EMGS status reached 70% (Immigration review in progress).'),
                ],
                'comm_ref': None,
                'comm_days_ago': None
            },
            # 4. Registration in Progress + EMGS 35%
            {
                'app_status': StudentTicket.ApplicationStatus.ACCEPTED,
                'reg_status': StudentTicket.RegistrationStatus.IN_PROGRESS,
                'comm_status': StudentTicket.CommissionStatus.PENDING,
                'study_level': StudentTicket.StudyLevel.PHD,
                'emgs': '35%',
                'priority': StudentTicket.Priority.NORMAL,
                'days_ago': 18,
                'payout_days': None,
                'stages': [
                    ('Application Created', 'Initial ticket created.'),
                    ('Application Submitted', 'Docs submitted to UCSI.'),
                    ('University Accepted', 'Offer accepted.'),
                    ('EMGS Stage Updated', 'EMGS in review (35%).'),
                ],
                'comm_ref': None,
                'comm_days_ago': None
            },
            # 5. Pending Review
            {
                'app_status': StudentTicket.ApplicationStatus.UNDER_REVIEW,
                'reg_status': StudentTicket.RegistrationStatus.PENDING,
                'comm_status': StudentTicket.CommissionStatus.PENDING,
                'study_level': StudentTicket.StudyLevel.LANGUAGE,
                'emgs': '15%',
                'priority': StudentTicket.Priority.NORMAL,
                'days_ago': 16,
                'payout_days': None,
                'stages': [
                    ('Application Created', 'Ticket created.'),
                    ('Application Submitted', 'Pending university review.'),
                ],
                'comm_ref': None,
                'comm_days_ago': None
            },
            # 6. Rejected
            {
                'app_status': StudentTicket.ApplicationStatus.REJECTED,
                'reg_status': StudentTicket.RegistrationStatus.REJECTED,
                'comm_status': StudentTicket.CommissionStatus.CANCELLED,
                'study_level': StudentTicket.StudyLevel.BACHELOR,
                'emgs': '0%',
                'priority': StudentTicket.Priority.NORMAL,
                'days_ago': 25,
                'loss_reason': StudentTicket.LossReason.UNI_REJECTED,
                'payout_days': None,
                'stages': [
                    ('Application Created', 'Initial application.'),
                    ('Application Submitted', 'Submitted to faculty.'),
                    ('Application Rejected', 'Academic requirements not met for Bachelor program.'),
                ],
                'comm_ref': None,
                'comm_days_ago': None
            }
        ]

        now = timezone.now()

        for idx, (code, fname, lname, email, phone, nat, pass_no, agent) in enumerate(students_info):
            student, _ = Student.objects.get_or_create(
                student_id=code,
                defaults={
                    'first_name': fname,
                    'last_name': lname,
                    'email': email,
                    'phone': phone,
                    'nationality': nat,
                    'passport_number': pass_no,
                    'created_by': agent
                }
            )

            scenario = ticket_scenarios[idx % len(ticket_scenarios)]
            prog = created_programs[idx % len(created_programs)]
            uni = prog.university

            if uni.commission_type == 'PERCENTAGE':
                comm_amount = (prog.tuition_fee * uni.default_commission_rate) / 100
            else:
                comm_amount = uni.default_commission_rate

            tck_id = f'TCK-{10240 + idx}'
            ticket_created_at = now - timedelta(days=scenario.get('days_ago', 20))
            registered_time = now - timedelta(days=scenario.get('days_ago', 20) - 15) if scenario['reg_status'] == StudentTicket.RegistrationStatus.REGISTERED else None

            ticket, _ = StudentTicket.objects.update_or_create(
                ticket_id=tck_id,
                defaults={
                    'student': student,
                    'university': uni,
                    'program': prog,
                    'study_level': scenario.get('study_level', StudentTicket.StudyLevel.BACHELOR),
                    'study_field': prog.name,
                    'intake': 'September 2026',
                    'application_status': scenario['app_status'],
                    'registration_status': scenario['reg_status'],
                    'commission_status': scenario['comm_status'],
                    'commission_amount': comm_amount,
                    'commission_currency': prog.currency,
                    'priority': scenario['priority'],
                    'emgs_progress': scenario['emgs'],
                    'marketing_employee': agent,
                    'assigned_employee': agent,
                    'notes': f'Student interested in {prog.name}. Intake Sept 2026.',
                    'submitted_at': ticket_created_at,
                    'offer_received_at': ticket_created_at + timedelta(days=5) if scenario['app_status'] == StudentTicket.ApplicationStatus.ACCEPTED else None,
                    'emgs_approved_at': ticket_created_at + timedelta(days=12) if scenario['emgs'] in ['70%', '100%'] else None,
                    'visa_approved_at': ticket_created_at + timedelta(days=15) if scenario['emgs'] == '100%' else None,
                    'registered_at': registered_time,
                    'commission_eligible_at': registered_time,
                    'last_activity_at': ticket_created_at if idx % 3 == 0 else now,
                    'loss_reason': scenario.get('loss_reason', None),
                }
            )

            # Create Timeline Steps
            ticket.timeline.all().delete()
            for step_idx, (stage, desc) in enumerate(scenario['stages']):
                step_time = ticket_created_at + timedelta(days=step_idx * 3)
                th = TicketStatusHistory.objects.create(
                    ticket=ticket,
                    stage=stage,
                    status_badge='success' if 'Registered' in stage or 'Received' in stage or 'Approved' in stage else ('danger' if 'Rejected' in stage else 'info'),
                    description=desc,
                    author=agent if step_idx % 2 == 0 else reg_staff
                )
                TicketStatusHistory.objects.filter(pk=th.pk).update(created_at=step_time)

            # Create / Sync Commission
            expected_date = (ticket_created_at + timedelta(days=30)).date()
            comm, _ = Commission.objects.update_or_create(
                ticket=ticket,
                defaults={
                    'student': student,
                    'university': uni,
                    'marketing_employee': agent,
                    'amount': comm_amount,
                    'currency': prog.currency,
                    'status': scenario['comm_status'],
                    'expected_date': expected_date,
                    'notes': f'Commission for {ticket.ticket_id}'
                }
            )
            if scenario['comm_status'] == StudentTicket.CommissionStatus.RECEIVED:
                comm.status = Commission.Status.RECEIVED
                received_days_delta = scenario.get('payout_days', 30) or 30
                comm.received_date = (registered_time.date() + timedelta(days=received_days_delta)) if registered_time else (ticket_created_at.date() + timedelta(days=30))
                comm.payment_reference = scenario.get('comm_ref', f'TT-REF-{1000+idx}')
                comm.save()

            # Create sample notification
            Notification.objects.create(
                recipient=agent,
                title=f'Ticket #{ticket.ticket_id} ({student.full_name})',
                message=f'Status updated to: {ticket.get_registration_status_display()}',
                notification_type='STATUS_CHANGE',
                link=f'/registrations/tickets/{ticket.pk}/'
            )

            # Create sample activity log
            ActivityLog.objects.create(
                user=agent,
                action=f'Created Student Ticket #{ticket.ticket_id}',
                object_repr=ticket.ticket_id
            )

        self.stdout.write(self.style.SUCCESS('Realistic Student Tickets, Timeline History, Commissions, and Notifications created successfully!'))
