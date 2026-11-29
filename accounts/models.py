import bcrypt
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

class User(AbstractUser):
    class Roles(models.TextChoices):
        SUPER_ADMIN = 'SUPER_ADMIN', 'Super Admin / Owner'
        MANAGER = 'MANAGER', 'Manager'
        MARKETING_EMPLOYEE = 'MARKETING_EMPLOYEE', 'Marketing Employee'
        REGISTRATION_STAFF = 'REGISTRATION_STAFF', 'Registration Staff'

    role = models.CharField(
        max_length=25,
        choices=Roles.choices,
        default=Roles.MARKETING_EMPLOYEE,
        db_index=True,
        help_text='System role determining access permissions'
    )
    phone = models.CharField(max_length=30, blank=True, null=True)
    job_title = models.CharField(max_length=100, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, default='Marketing')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    is_approved = models.BooleanField(default=True, help_text='Admin approval for account activation')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_joined']
        indexes = [
            models.Index(fields=['role', 'is_active']),
            models.Index(fields=['email']),
        ]

    def __str__(self):
        full = self.get_full_name()
        return f"{full} ({self.get_role_display()})" if full else f"{self.username} ({self.get_role_display()})"

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    @property
    def is_super_admin(self):
        return self.role == self.Roles.SUPER_ADMIN or self.is_superuser

    @property
    def is_manager(self):
        return self.role in [self.Roles.SUPER_ADMIN, self.Roles.MANAGER] or self.is_superuser

    @property
    def is_marketing(self):
        return self.role == self.Roles.MARKETING_EMPLOYEE

    @property
    def is_registration(self):
        return self.role == self.Roles.REGISTRATION_STAFF

    @property
    def role_badge_class(self):
        mapping = {
            self.Roles.SUPER_ADMIN: 'bg-purple-100 text-purple-800 border-purple-200',
            self.Roles.MANAGER: 'bg-blue-100 text-blue-800 border-blue-200',
            self.Roles.MARKETING_EMPLOYEE: 'bg-emerald-100 text-emerald-800 border-emerald-200',
            self.Roles.REGISTRATION_STAFF: 'bg-amber-100 text-amber-800 border-amber-200',
        }
        return mapping.get(self.role, 'bg-gray-100 text-gray-800')


class AdminInviteCode(models.Model):
    """
    Stores cryptographically hashed secret codes for Manager / Admin role creation.
    """
    code_hash = models.CharField(
        max_length=255, 
        help_text='Bcrypt salted hash of the secret code'
    )
    assigned_role = models.CharField(
        max_length=50, 
        choices=User.Roles.choices,
        default=User.Roles.MANAGER,
        help_text='Role granted when this code is validated'
    )
    is_active = models.BooleanField(default=True)
    max_uses = models.PositiveIntegerField(
        default=5, 
        help_text='Maximum number of times this code can be used (0 for unlimited)'
    )
    times_used = models.PositiveIntegerField(default=0)
    expires_at = models.DateTimeField(
        blank=True, 
        null=True, 
        help_text='Optional expiration timestamp'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def set_code(self, raw_code: str):
        """Hashes raw secret code using bcrypt with cost factor 12."""
        salt = bcrypt.gensalt(rounds=12)
        self.code_hash = bcrypt.hashpw(raw_code.encode('utf-8'), salt).decode('utf-8')

    def verify_code(self, raw_code: str) -> bool:
        """Verifies raw code against bcrypt hash in constant time."""
        if not self.is_active:
            return False
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        if self.max_uses > 0 and self.times_used >= self.max_uses:
            return False
        try:
            return bcrypt.checkpw(
                raw_code.encode('utf-8'), 
                self.code_hash.encode('utf-8')
            )
        except Exception:
            return False

    def mark_used(self):
        """Increments usage count and deactivates if depleted."""
        self.times_used += 1
        if self.max_uses > 0 and self.times_used >= self.max_uses:
            self.is_active = False
        self.save(update_fields=['times_used', 'is_active', 'updated_at'])

    def __str__(self):
        return f"Invite Code for {self.get_assigned_role_display()} (Used {self.times_used}/{self.max_uses or '∞'})"
