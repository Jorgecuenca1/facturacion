from django import forms
from .models import CuentaContable, AsientoContable, LineaAsiento


class CuentaContableForm(forms.ModelForm):
    class Meta:
        model = CuentaContable
        fields = ['codigo', 'nombre', 'tipo_cuenta', 'padre', 'nivel', 'es_detalle', 'activa']
        widgets = {
            'codigo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: 110505'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de la cuenta'}),
            'tipo_cuenta': forms.Select(attrs={'class': 'form-select'}),
            'padre': forms.Select(attrs={'class': 'form-select'}),
            'nivel': forms.NumberInput(attrs={'class': 'form-control'}),
            'es_detalle': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'activa': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class AsientoContableForm(forms.ModelForm):
    class Meta:
        model = AsientoContable
        fields = ['tipo_diario', 'fecha', 'descripcion', 'referencia']
        widgets = {
            'tipo_diario': forms.Select(attrs={'class': 'form-select'}),
            'fecha': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Descripcion del asiento'}),
            'referencia': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Referencia (opcional)'}),
        }


class LineaAsientoForm(forms.ModelForm):
    class Meta:
        model = LineaAsiento
        fields = ['cuenta', 'descripcion', 'debito', 'credito', 'tercero']
        widgets = {
            'cuenta': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Descripcion'}),
            'debito': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'credito': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'tercero': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Tercero (opcional)'}),
        }
