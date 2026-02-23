from django import forms
from .models import TipoEmpleado, Empleado, ConceptoNomina, PeriodoNomina, DetalleNomina


class TipoEmpleadoForm(forms.ModelForm):
    class Meta:
        model = TipoEmpleado
        fields = ['nombre', 'aplica_seguridad_social', 'aplica_prestaciones']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del tipo de empleado'}),
            'aplica_seguridad_social': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'aplica_prestaciones': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class EmpleadoForm(forms.ModelForm):
    class Meta:
        model = Empleado
        fields = [
            'user', 'tipo_empleado', 'tipo_documento', 'numero_documento',
            'nombres', 'apellidos', 'email', 'telefono', 'direccion',
            'fecha_nacimiento', 'fecha_ingreso', 'fecha_retiro',
            'tipo_contrato', 'cargo', 'departamento', 'salario_base', 'activo',
        ]
        widgets = {
            'user': forms.Select(attrs={'class': 'form-select'}),
            'tipo_empleado': forms.Select(attrs={'class': 'form-select'}),
            'tipo_documento': forms.Select(attrs={'class': 'form-select'}),
            'numero_documento': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Numero de documento'}),
            'nombres': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombres'}),
            'apellidos': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellidos'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Telefono'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Direccion'}),
            'fecha_nacimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_ingreso': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_retiro': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'tipo_contrato': forms.Select(attrs={'class': 'form-select'}),
            'cargo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cargo'}),
            'departamento': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Departamento'}),
            'salario_base': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Salario base'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ConceptoNominaForm(forms.ModelForm):
    class Meta:
        model = ConceptoNomina
        fields = [
            'codigo', 'nombre', 'tipo', 'es_porcentaje',
            'valor_defecto', 'porcentaje_defecto', 'activo', 'obligatorio',
        ]
        widgets = {
            'codigo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: DEV001'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del concepto'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'es_porcentaje': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'valor_defecto': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'porcentaje_defecto': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'obligatorio': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class PeriodoNominaForm(forms.ModelForm):
    class Meta:
        model = PeriodoNomina
        fields = ['nombre', 'tipo', 'fecha_inicio', 'fecha_fin']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Nomina Enero 2026'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'fecha_inicio': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_fin': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class NominaDetalleForm(forms.ModelForm):
    class Meta:
        model = DetalleNomina
        fields = ['concepto', 'cantidad', 'base', 'valor']
        widgets = {
            'concepto': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'base': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'valor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }
