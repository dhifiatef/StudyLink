from django import forms
from .models import Commission

class MarkCommissionReceivedForm(forms.Form):
    received_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
        required=True
    )
    payment_reference = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. TT-88392019 / INV-9901'}),
        required=True
    )
    notes = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-textarea', 'rows': 3, 'placeholder': 'Payment notes, bank details, deduction remarks...'}),
        required=False
    )

class CommissionEditForm(forms.ModelForm):
    class Meta:
        model = Commission
        fields = ['amount', 'currency', 'status', 'expected_date', 'received_date', 'payment_reference', 'invoice_number', 'notes']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-input'}),
            'currency': forms.TextInput(attrs={'class': 'form-input'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'expected_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'received_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'payment_reference': forms.TextInput(attrs={'class': 'form-input'}),
            'invoice_number': forms.TextInput(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-textarea', 'rows': 3}),
        }
