from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, AdminInviteCode

class LoginForm(forms.Form):
    username_or_email = forms.CharField(
        label='Username or Email',
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter username or email',
            'autocomplete': 'username',
            'autofocus': 'autofocus'
        })
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter password',
            'autocomplete': 'current-password'
        })
    )
    remember_me = forms.BooleanField(required=False, initial=False)

    def clean(self):
        cleaned_data = super().clean()
        username_or_email = cleaned_data.get('username_or_email')
        password = cleaned_data.get('password')

        if username_or_email and password:
            user = None
            if '@' in username_or_email:
                try:
                    user_obj = User.objects.get(email__iexact=username_or_email)
                    user = authenticate(username=user_obj.username, password=password)
                except User.DoesNotExist:
                    pass
            if not user:
                user = authenticate(username=username_or_email, password=password)

            if not user:
                raise forms.ValidationError('Invalid username/email or password.')
            if not user.is_active:
                raise forms.ValidationError('This account has been disabled. Please contact the administrator.')
            cleaned_data['user'] = user
        return cleaned_data


class SignUpForm(forms.ModelForm):
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Create a password (min 6 chars)'}),
        validators=[validate_password]
    )
    confirm_password = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Confirm your password'})
    )
    admin_secret_code = forms.CharField(
        label='Admin Secret Code',
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter Admin Secret Code (Required for Manager)',
            'autocomplete': 'off',
            'id': 'id_admin_secret_code'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'role', 'department']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Choose username'}),
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'email@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+60 12-345 6789'}),
            'role': forms.Select(attrs={'class': 'form-select', 'id': 'id_role'}),
            'department': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Marketing / Admissions'}),
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('This username is already taken. Please choose another.')
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email address already exists.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        role = cleaned_data.get('role')
        admin_secret_code = cleaned_data.get('admin_secret_code', '').strip()

        # Password matching check
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', 'Passwords do not match.')

        # 3. Backend Verification for Manager Role & Bcrypt Admin Secret Code
        if role == User.Roles.MANAGER:
            if not admin_secret_code:
                self.add_error('admin_secret_code', 'Security Verification: Admin Secret Code is required to create a Manager account.')
            else:
                # Find matching active invite code
                active_codes = AdminInviteCode.objects.filter(is_active=True, assigned_role=User.Roles.MANAGER)
                matched_code = None
                for invite in active_codes:
                    if invite.verify_code(admin_secret_code):
                        matched_code = invite
                        break
                
                if not matched_code:
                    self.add_error('admin_secret_code', 'Security Error: The provided Admin Secret Code is invalid, expired, or maximum redemptions reached.')
                else:
                    cleaned_data['matched_invite'] = matched_code

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        user.is_approved = True
        user.is_active = True
        
        # Grant staff status if Manager
        if user.role == User.Roles.MANAGER:
            user.is_staff = True

        if commit:
            user.save()
            # Mark secret code used if redeemed
            matched_invite = self.cleaned_data.get('matched_invite')
            if matched_invite:
                matched_invite.mark_used()
        return user

class TeamAccountCreationForm(forms.ModelForm):
    password = forms.CharField(
        label='Temporary Password',
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Temporary Password (min 6 chars)'}),
        validators=[validate_password]
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'role', 'department', 'job_title']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Username'}),
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'corporate@studylink.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+60 12-345 6789'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'department': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Marketing / Operations'}),
            'job_title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Senior Consultant'}),
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email address already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        user.is_approved = True
        user.is_active = True
        if user.role == User.Roles.MANAGER:
            user.is_staff = True
        if commit:
            user.save()
        return user


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'job_title', 'department', 'avatar']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input'}),
            'phone': forms.TextInput(attrs={'class': 'form-input'}),
            'job_title': forms.TextInput(attrs={'class': 'form-input'}),
            'department': forms.TextInput(attrs={'class': 'form-input'}),
            'avatar': forms.FileInput(attrs={'class': 'form-input'}),
        }
