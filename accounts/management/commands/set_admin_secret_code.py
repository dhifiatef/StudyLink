from django.core.management.base import BaseCommand
from accounts.models import AdminInviteCode, User

class Command(BaseCommand):
    help = 'Creates or updates a Bcrypt-hashed Admin/Manager Secret Code'

    def add_arguments(self, parser):
        parser.add_argument('--code', type=str, default='STUDYLINK-MGR-2026', help='The plain-text secret code to hash')
        parser.add_argument('--uses', type=int, default=50, help='Maximum allowed redemptions')
        parser.add_argument('--role', type=str, default=User.Roles.MANAGER, help='Role to grant')

    def handle(self, *args, **options):
        raw_code = options['code']
        max_uses = options['uses']
        role = options['role']

        invite = AdminInviteCode(assigned_role=role, max_uses=max_uses)
        invite.set_code(raw_code)
        invite.save()

        self.stdout.write(self.style.SUCCESS(
            f"Successfully generated Bcrypt-hashed secret code for {role}!\n"
            f" - Plain Code: {raw_code}\n"
            f" - Bcrypt Hash: {invite.code_hash[:25]}...\n"
            f" - Max Uses: {max_uses}"
        ))
