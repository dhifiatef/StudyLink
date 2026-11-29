from django import forms
from .models import University, Program, CommissionRule

class UniversityForm(forms.ModelForm):
    class Meta:
        model = University
        fields = [
            'name', 'code', 'institution_type', 'country', 'city', 'address',
            'contact_person', 'email', 'phone', 'website',
            'commission_type', 'default_commission_rate', 'default_currency',
            'is_active', 'notes', 'logo'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Asia Pacific University'}),
            'code': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. APU'}),
            'institution_type': forms.Select(attrs={'class': 'form-select'}),
            'country': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Country'}),
            'city': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'City'}),
            'address': forms.Textarea(attrs={'class': 'form-textarea', 'rows': 2}),
            'contact_person': forms.TextInput(attrs={'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-input'}),
            'phone': forms.TextInput(attrs={'class': 'form-input'}),
            'website': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'https://...'}),
            'commission_type': forms.Select(attrs={'class': 'form-select'}),
            'default_commission_rate': forms.NumberInput(attrs={'class': 'form-input'}),
            'default_currency': forms.TextInput(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-textarea', 'rows': 3}),
            'logo': forms.FileInput(attrs={'class': 'form-input-file'}),
        }

class ProgramForm(forms.ModelForm):
    class Meta:
        model = Program
        fields = ['university', 'name', 'code', 'degree_level', 'duration', 'tuition_fee', 'currency', 'intake_months', 'is_active']
        widgets = {
            'university': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. BSc in Computer Science'}),
            'code': forms.TextInput(attrs={'class': 'form-input'}),
            'degree_level': forms.Select(attrs={'class': 'form-select'}),
            'duration': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. 3 Years'}),
            'tuition_fee': forms.NumberInput(attrs={'class': 'form-input'}),
            'currency': forms.TextInput(attrs={'class': 'form-input'}),
            'intake_months': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'March, July, November'}),
        }
