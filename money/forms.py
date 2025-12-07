from django import forms
from .models import Asset, Liability, Transaction

class AssetForm(forms.ModelForm):
    class Meta:
        model = Asset
        fields = ['name', 'description', 'value']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'value': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class LiabilityForm(forms.ModelForm):
    class Meta:
        model = Liability
        fields = ['name', 'description', 'value']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'value': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class TransactionForm(forms.ModelForm):
    asset = forms.ModelChoiceField(queryset=Asset.objects.none(), required=False, widget=forms.Select(attrs={'class': 'form-control'}))
    liability = forms.ModelChoiceField(queryset=Liability.objects.none(), required=False, widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model = Transaction
        fields = ['type', 'category', 'amount', 'description', 'date', 'asset', 'liability']
        widgets = {
            'type': forms.Select(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['asset'].queryset = Asset.objects.filter(user=user)
            self.fields['liability'].queryset = Liability.objects.filter(user=user)

    def clean(self):
        cleaned_data = super().clean()
        transaction_type = cleaned_data.get('type')
        category = cleaned_data.get('category')
        asset = cleaned_data.get('asset')
        liability = cleaned_data.get('liability')
        if transaction_type == 'debit':
            if not category:
                self.add_error('category', 'Category is required for debit transactions.')
            if category == 'asset' and not asset:
                self.add_error('asset', 'Select an asset for this category.')
            if category == 'liability' and not liability:
                self.add_error('liability', 'Select a liability for this category.')
            if category == 'expense' and (asset or liability):
                self.add_error('category', 'No asset or liability needed for expenses.')
        else:  # credit
            if category:
                self.add_error('category', 'Category not needed for credits.')
            if asset or liability:
                self.add_error('type', 'No asset or liability for credits.')
        return cleaned_data

class ReportForm(forms.Form):
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))
    end_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))