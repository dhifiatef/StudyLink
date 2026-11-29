from django import forms
from .models import StudentDocument

class StudentDocumentUploadForm(forms.ModelForm):
    class Meta:
        model = StudentDocument
        fields = ['student', 'ticket', 'document_type', 'title', 'file', 'notes']
        widgets = {
            'student': forms.HiddenInput(),
            'ticket': forms.HiddenInput(),
            'document_type': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Passport Copy - Valid until 2030'}),
            'file': forms.FileInput(attrs={'class': 'form-input-file'}),
            'notes': forms.Textarea(attrs={'class': 'form-textarea', 'rows': 2, 'placeholder': 'Optional document remarks...'}),
        }
