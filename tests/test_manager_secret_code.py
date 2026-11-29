from django.test import TestCase, Client
from django.urls import reverse
from accounts.models import User, AdminInviteCode
from accounts.forms import SignUpForm

class AdminSecretCodeSecurityTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Seed an active Manager invite code
        self.invite = AdminInviteCode.objects.create(
            assigned_role=User.Roles.MANAGER,
            max_uses=2
        )
        self.raw_secret = 'SECRET-PASS-2026'
        self.invite.set_code(self.raw_secret)
        self.invite.save()

    def test_bcrypt_hash_verification(self):
        self.assertTrue(self.invite.verify_code('SECRET-PASS-2026'))
        self.assertFalse(self.invite.verify_code('WRONG-CODE'))

    def test_consultant_registration_without_secret_code(self):
        form_data = {
            'username': 'consultant_test',
            'first_name': 'Test',
            'last_name': 'Consultant',
            'email': 'consultant@test.com',
            'role': User.Roles.MARKETING_EMPLOYEE,
            'password': 'StrongPassword@123',
            'confirm_password': 'StrongPassword@123',
            'admin_secret_code': '',
        }
        form = SignUpForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(user.role, User.Roles.MARKETING_EMPLOYEE)

    def test_manager_registration_fails_when_code_missing(self):
        form_data = {
            'username': 'manager_missing_code',
            'first_name': 'Manager',
            'last_name': 'User',
            'email': 'manager_missing@test.com',
            'role': User.Roles.MANAGER,
            'password': 'StrongPassword@123',
            'confirm_password': 'StrongPassword@123',
            'admin_secret_code': '',
        }
        form = SignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('admin_secret_code', form.errors)

    def test_manager_registration_fails_when_code_incorrect(self):
        form_data = {
            'username': 'manager_wrong_code',
            'first_name': 'Manager',
            'last_name': 'User',
            'email': 'manager_wrong@test.com',
            'role': User.Roles.MANAGER,
            'password': 'StrongPassword@123',
            'confirm_password': 'StrongPassword@123',
            'admin_secret_code': 'INVALID-CODE-999',
        }
        form = SignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('admin_secret_code', form.errors)

    def test_manager_registration_succeeds_with_valid_code(self):
        form_data = {
            'username': 'manager_valid',
            'first_name': 'Manager',
            'last_name': 'Success',
            'email': 'manager_valid@test.com',
            'role': User.Roles.MANAGER,
            'password': 'StrongPassword@123',
            'confirm_password': 'StrongPassword@123',
            'admin_secret_code': 'SECRET-PASS-2026',
        }
        form = SignUpForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(user.role, User.Roles.MANAGER)
        self.assertTrue(user.is_staff)

        # Check that usage counter incremented
        self.invite.refresh_from_db()
        self.assertEqual(self.invite.times_used, 1)
        self.assertTrue(self.invite.is_active)
