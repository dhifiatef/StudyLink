from datetime import timedelta, date
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth import get_user_model
from accounts.models import User
from universities.models import University, Program
from students.models import Student
from registrations.models import StudentTicket
from commissions.models import Commission
from analytics.services.financial_analytics import (
    calculate_commission_payout_analytics,
    calculate_revenue_loss_analytics
)
from analytics.services.funnel_analytics import calculate_funnel_analytics
from analytics.services.demographic_analytics import calculate_demographic_analytics
from analytics.services.program_analytics import calculate_program_analytics
from analytics.services.alert_analytics import calculate_stagnant_ticket_alerts
from analytics.selectors import (
    get_financial_bi_data,
    get_funnel_bi_data,
    get_demographic_bi_data,
    get_program_bi_data,
    get_alert_bi_data
)
from analytics.tasks import run_all_bi_aggregations
from analytics.models import (
    UniversityCommissionAnalytics,
    FunnelStageAnalytics,
    NationalityAnalytics,
    ProgramAnalytics,
    StagnantAlertRecord
)

class AnalyticsBITestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.now = timezone.now()

        # Users
        self.manager = User.objects.create_user(
            username='mgr_bi',
            email='mgr@studylink.com',
            password='Password@123',
            role=User.Roles.MANAGER,
            first_name='Sarah',
            last_name='Manager'
        )

        self.consultant = User.objects.create_user(
            username='consultant_bi',
            email='consultant@studylink.com',
            password='Password@123',
            role=User.Roles.MARKETING_EMPLOYEE,
            first_name='Ahmed',
            last_name='Consultant'
        )

        # University & Program
        self.uni_apu = University.objects.create(
            name='APU University',
            code='APU_TEST',
            city='Kuala Lumpur',
            country='Malaysia',
            commission_type='PERCENTAGE',
            default_commission_rate=15.00
        )

        self.prog_cs = Program.objects.create(
            university=self.uni_apu,
            name='BSc Computer Science',
            degree_level='BACHELOR',
            tuition_fee=Decimal('10000.00'),
            duration='3 Years',
            currency='USD'
        )

        # Student 1 (Registered + Paid Commission)
        self.student1 = Student.objects.create(
            student_id='ST-BI-001',
            first_name='Ali',
            last_name='Hassan',
            email='ali@test.com',
            nationality='Saudi Arabia',
            created_by=self.consultant
        )

        self.ticket1 = StudentTicket.objects.create(
            ticket_id='TCK-BI-001',
            student=self.student1,
            university=self.uni_apu,
            program=self.prog_cs,
            study_level=StudentTicket.StudyLevel.BACHELOR,
            intake='September 2026',
            application_status=StudentTicket.ApplicationStatus.ACCEPTED,
            registration_status=StudentTicket.RegistrationStatus.REGISTERED,
            commission_status=StudentTicket.CommissionStatus.RECEIVED,
            commission_amount=Decimal('1500.00'),
            marketing_employee=self.consultant,
            submitted_at=self.now - timedelta(days=60),
            offer_received_at=self.now - timedelta(days=50),
            emgs_approved_at=self.now - timedelta(days=40),
            visa_approved_at=self.now - timedelta(days=35),
            registered_at=self.now - timedelta(days=30),
            commission_eligible_at=self.now - timedelta(days=30),
            last_activity_at=self.now - timedelta(days=5)
        )

        self.comm1 = Commission.objects.create(
            ticket=self.ticket1,
            student=self.student1,
            university=self.uni_apu,
            marketing_employee=self.consultant,
            amount=Decimal('1500.00'),
            status=Commission.Status.RECEIVED,
            received_date=(self.now - timedelta(days=5)).date(),
            expected_date=(self.now - timedelta(days=10)).date()
        )

        # Student 2 (Rejected / Loss)
        self.student2 = Student.objects.create(
            student_id='ST-BI-002',
            first_name='Omar',
            last_name='Kareem',
            email='omar@test.com',
            nationality='Egypt',
            created_by=self.consultant
        )

        self.ticket2 = StudentTicket.objects.create(
            ticket_id='TCK-BI-002',
            student=self.student2,
            university=self.uni_apu,
            program=self.prog_cs,
            study_level=StudentTicket.StudyLevel.BACHELOR,
            intake='September 2026',
            application_status=StudentTicket.ApplicationStatus.REJECTED,
            registration_status=StudentTicket.RegistrationStatus.REJECTED,
            commission_status=StudentTicket.CommissionStatus.CANCELLED,
            commission_amount=Decimal('1500.00'),
            marketing_employee=self.consultant,
            loss_reason=StudentTicket.LossReason.UNI_REJECTED,
            last_activity_at=self.now - timedelta(days=22)
        )

    def test_commission_payout_analytics(self):
        data = calculate_commission_payout_analytics()
        self.assertIn('overall_average_payout_days', data)
        self.assertIn('paid_commissions_count', data)
        self.assertEqual(data['paid_commissions_count'], 1)
        self.assertEqual(data['total_paid_revenue'], 1500.00)
        self.assertTrue(len(data['universities']) >= 1)

    def test_revenue_loss_analytics(self):
        data = calculate_revenue_loss_analytics()
        self.assertIn('total_lost_revenue', data)
        self.assertEqual(data['total_lost_revenue'], 1500.00)
        self.assertEqual(data['total_lost_count'], 1)
        self.assertTrue(len(data['loss_by_reason']) >= 1)

    def test_funnel_analytics(self):
        data = calculate_funnel_analytics()
        self.assertEqual(len(data['stages']), 13)
        self.assertIn('overall_funnel_conversion_rate', data)
        self.assertTrue(data['total_applicants'] >= 2)

    def test_demographic_analytics(self):
        data = calculate_demographic_analytics()
        self.assertTrue(len(data['countries']) >= 2)
        nationalities = [c['nationality'] for c in data['countries']]
        self.assertIn('Saudi Arabia', nationalities)
        self.assertIn('Egypt', nationalities)

    def test_program_analytics(self):
        data = calculate_program_analytics()
        self.assertTrue(len(data['degree_distribution']) >= 1)
        self.assertTrue(len(data['programs']) >= 1)

    def test_stagnant_ticket_alerts(self):
        data = calculate_stagnant_ticket_alerts()
        self.assertIn('total_alerts', data)
        self.assertIn('critical_count', data)

    def test_bi_background_aggregation_task(self):
        result = run_all_bi_aggregations()
        self.assertEqual(result['status'], 'SUCCESS')
        self.assertTrue(FunnelStageAnalytics.objects.count() == 13)
        self.assertTrue(NationalityAnalytics.objects.count() >= 1)

    def test_rbac_access_manager_allowed(self):
        self.client.force_login(self.manager)
        response = self.client.get(reverse('analytics:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Business Intelligence & Analytics Hub')
        self.assertContains(response, 'Average Payout Duration')

    def test_rbac_access_consultant_redirected(self):
        self.client.force_login(self.consultant)
        response = self.client.get(reverse('analytics:dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_api_json_endpoints(self):
        self.client.force_login(self.manager)
        endpoints = [
            'analytics:api_financial',
            'analytics:api_funnel',
            'analytics:api_demographics',
            'analytics:api_programs',
            'analytics:api_alerts',
        ]
        for ep in endpoints:
            response = self.client.get(reverse(ep))
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response['Content-Type'], 'application/json')

    def test_csv_exports(self):
        self.client.force_login(self.manager)
        datasets = ['financial', 'funnel', 'demographics', 'programs', 'alerts']
        for ds in datasets:
            response = self.client.get(reverse('analytics:export_csv', kwargs={'dataset_type': ds}))
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response['Content-Type'], 'text/csv')
