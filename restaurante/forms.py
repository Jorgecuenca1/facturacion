from django import forms
from .models import (
    Mesa, CategoriaMenu, ItemMenu, Orden, DetalleOrden, ReservaRestaurante
)


class MesaForm(forms.ModelForm):
    class Meta:
        model = Mesa
        fields = ['numero', 'capacidad', 'ubicacion', 'estado', 'activa']
        widgets = {
            'numero': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ej: 1, A1, B2'
            }),
            'capacidad': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '1'
            }),
            'ubicacion': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ej: Terraza, Interior, Barra'
            }),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'activa': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CategoriaMenuForm(forms.ModelForm):
    class Meta:
        model = CategoriaMenu
        fields = ['nombre', 'descripcion', 'orden', 'activa']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Nombre de la categoria'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': 'Descripcion'
            }),
            'orden': forms.NumberInput(attrs={
                'class': 'form-control', 'placeholder': '0'
            }),
            'activa': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ItemMenuForm(forms.ModelForm):
    class Meta:
        model = ItemMenu
        fields = ['nombre', 'descripcion', 'precio', 'categoria', 'producto', 'disponible', 'tiempo_preparacion']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Nombre del plato'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': 'Descripcion del plato'
            }),
            'precio': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01', 'placeholder': 'Precio'
            }),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'producto': forms.Select(attrs={'class': 'form-select'}),
            'disponible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'tiempo_preparacion': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '1', 'placeholder': 'Minutos'
            }),
        }


class OrdenForm(forms.ModelForm):
    class Meta:
        model = Orden
        fields = ['mesa', 'cliente', 'observaciones']
        widgets = {
            'mesa': forms.Select(attrs={'class': 'form-select'}),
            'cliente': forms.Select(attrs={'class': 'form-select'}),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': 'Observaciones'
            }),
        }


class DetalleOrdenForm(forms.ModelForm):
    class Meta:
        model = DetalleOrden
        fields = ['item_menu', 'cantidad', 'notas']
        widgets = {
            'item_menu': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '1', 'value': '1'
            }),
            'notas': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Notas especiales'
            }),
        }


class ReservaRestauranteForm(forms.ModelForm):
    class Meta:
        model = ReservaRestaurante
        fields = [
            'nombre_cliente', 'telefono', 'email', 'mesa',
            'fecha_hora', 'numero_personas', 'estado', 'notas'
        ]
        widgets = {
            'nombre_cliente': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Nombre del cliente'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Telefono'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control', 'placeholder': 'correo@ejemplo.com'
            }),
            'mesa': forms.Select(attrs={'class': 'form-select'}),
            'fecha_hora': forms.DateTimeInput(attrs={
                'class': 'form-control', 'type': 'datetime-local'
            }),
            'numero_personas': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '1'
            }),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'notas': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': 'Notas adicionales'
            }),
        }
