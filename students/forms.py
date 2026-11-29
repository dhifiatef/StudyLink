from django import forms
from .models import Student

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'student_id', 'first_name', 'last_name', 'email', 'phone',
            'nationality', 'date_of_birth', 'gender', 'passport_number',
            'passport_expiry', 'address', 'city', 'country_of_residence',
            'emergency_contact_name', 'emergency_contact_phone'
        ]
        widgets = {
            'student_id': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Auto-generated or e.g. ST-10245'}),
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'student@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+60 12-345 6789'}),
            'nationality': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Malaysia, China, India'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'passport_number': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'A12345678'}),
            'passport_expiry': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'address': forms.Textarea(attrs={'class': 'form-textarea', 'rows': 2, 'placeholder': 'Home Address'}),
            'city': forms.TextInput(attrs={'class': 'form-input'}),
            'country_of_residence': forms.TextInput(attrs={'class': 'form-input'}),
            'emergency_contact_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Contact Name'}),
            'emergency_contact_phone': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Contact Phone'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk and not self.initial.get('student_id'):
            self.fields['student_id'].required = False
            self.fields['student_id'].widget.attrs['placeholder'] = 'Auto-generated upon save'
