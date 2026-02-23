from django import forms
from .models import TipoVehiculo, Vehiculo, EspacioParqueadero, TicketParqueadero, AbonoMensual


class TipoVehiculoForm(forms.ModelForm):
    class Meta:
        model = TipoVehiculo
        fields = ['nombre', 'tarifa_hora', 'tarifa_dia', 'tarifa_mes']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ej: Carro, Moto, Bicicleta'
            }),
            'tarifa_hora': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01', 'min': '0'
            }),
            'tarifa_dia': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01', 'min': '0'
            }),
            'tarifa_mes': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01', 'min': '0'
            }),
        }


class VehiculoForm(forms.ModelForm):
    class Meta:
        model = Vehiculo
        fields = ['placa', 'tipo', 'marca', 'color', 'propietario', 'telefono']
        widgets = {
            'placa': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ej: ABC123',
                'style': 'text-transform: uppercase;'
            }),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'marca': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ej: Chevrolet, Yamaha'
            }),
            'color': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ej: Rojo, Azul'
            }),
            'propietario': forms.Select(attrs={'class': 'form-select'}),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ej: 3001234567'
            }),
        }

    def clean_placa(self):
        placa = self.cleaned_data.get('placa', '')
        return placa.upper().strip()


class EspacioForm(forms.ModelForm):
    class Meta:
        model = EspacioParqueadero
        fields = ['numero', 'nivel', 'tipo_vehiculo', 'estado', 'activo']
        widgets = {
            'numero': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ej: A-01, B-02'
            }),
            'nivel': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ej: 1, 2, Sotano'
            }),
            'tipo_vehiculo': forms.Select(attrs={'class': 'form-select'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TicketEntradaForm(forms.ModelForm):
    class Meta:
        model = TicketParqueadero
        fields = ['placa', 'tipo_vehiculo', 'espacio', 'observaciones']
        widgets = {
            'placa': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ingrese la placa',
                'style': 'text-transform: uppercase; font-size: 1.2rem; font-weight: bold;',
                'autofocus': True,
            }),
            'tipo_vehiculo': forms.Select(attrs={'class': 'form-select'}),
            'espacio': forms.Select(attrs={'class': 'form-select'}),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Observaciones opcionales...'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo mostrar espacios libres
        self.fields['espacio'].queryset = EspacioParqueadero.objects.filter(
            estado='libre', activo=True
        )
        self.fields['espacio'].required = False

    def clean_placa(self):
        placa = self.cleaned_data.get('placa', '')
        return placa.upper().strip()


class AbonoMensualForm(forms.ModelForm):
    class Meta:
        model = AbonoMensual
        fields = ['vehiculo', 'espacio', 'mes', 'valor', 'pagado']
        widgets = {
            'vehiculo': forms.Select(attrs={'class': 'form-select'}),
            'espacio': forms.Select(attrs={'class': 'form-select'}),
            'mes': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date'
            }),
            'valor': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01', 'min': '0'
            }),
            'pagado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['espacio'].required = False
        self.fields['espacio'].queryset = EspacioParqueadero.objects.filter(activo=True)
