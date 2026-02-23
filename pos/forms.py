from django import forms
from django.contrib.auth.models import User
from .models import (
    Customer, Product, Category, Supplier, Warehouse,
    StockMovement, BusinessProfile, POSStation, CustomerInteraction,
    Expense, ExpenseCategory, Subscription, CompanyUser
)


class LoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Usuario', 'autofocus': True})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contrasena'})
    )


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            'identification_document_id', 'identification', 'dv',
            'names', 'company', 'trade_name', 'email', 'phone',
            'address', 'legal_organization_id', 'tribute_id', 'municipality_id',
        ]
        widgets = {
            'identification_document_id': forms.Select(attrs={'class': 'form-select'}),
            'identification': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Numero de identificacion'}),
            'dv': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'DV (solo NIT)'}),
            'names': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombres completos'}),
            'company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Razon social (persona juridica)'}),
            'trade_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre comercial'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Telefono'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Direccion'}),
            'legal_organization_id': forms.Select(attrs={'class': 'form-select'}),
            'tribute_id': forms.Select(attrs={'class': 'form-select'}),
            'municipality_id': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '980 = Bogota'}),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'code_reference', 'name', 'price', 'cost_price', 'tax_rate',
            'unit_measure_id', 'standard_code_id', 'is_excluded',
            'tribute_id', 'active', 'barcode', 'category', 'supplier',
            'stock_quantity', 'min_stock',
        ]
        widgets = {
            'code_reference': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Codigo de referencia'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del producto'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Precio con IVA'}),
            'cost_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Precio de costo'}),
            'tax_rate': forms.Select(attrs={'class': 'form-select'}),
            'unit_measure_id': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '70 = Unidad'}),
            'standard_code_id': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_excluded': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'tribute_id': forms.Select(attrs={'class': 'form-select'}),
            'active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'barcode': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Codigo de barras'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'supplier': forms.Select(attrs={'class': 'form-select'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'min_stock': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description', 'active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de la categoria'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Descripcion'}),
            'active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ['name', 'contact_name', 'phone', 'email', 'address', 'nit', 'active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del proveedor'}),
            'contact_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Persona de contacto'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Telefono'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Direccion'}),
            'nit': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'NIT'}),
            'active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class WarehouseForm(forms.ModelForm):
    class Meta:
        model = Warehouse
        fields = ['name', 'address', 'is_default', 'active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de la bodega'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Direccion'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class StockMovementForm(forms.ModelForm):
    class Meta:
        model = StockMovement
        fields = ['product', 'warehouse', 'warehouse_destination', 'movement_type', 'quantity', 'unit_cost', 'reference', 'notes']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-select'}),
            'warehouse': forms.Select(attrs={'class': 'form-select'}),
            'warehouse_destination': forms.Select(attrs={'class': 'form-select'}),
            'movement_type': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'unit_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'reference': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Referencia'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class POSStationForm(forms.ModelForm):
    class Meta:
        model = POSStation
        fields = ['name', 'code', 'warehouse', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del punto'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Codigo unico'}),
            'warehouse': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class BusinessProfileForm(forms.ModelForm):
    class Meta:
        model = BusinessProfile
        fields = ['business_name', 'business_type', 'nit', 'address', 'phone', 'email']
        widgets = {
            'business_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del negocio'}),
            'business_type': forms.Select(attrs={'class': 'form-select'}),
            'nit': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'NIT'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Direccion'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Telefono'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
        }


class CustomerInteractionForm(forms.ModelForm):
    class Meta:
        model = CustomerInteraction
        fields = ['interaction_type', 'subject', 'notes', 'next_followup']
        widgets = {
            'interaction_type': forms.Select(attrs={'class': 'form-select'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Asunto'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Notas de la interaccion'}),
            'next_followup': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class ExpenseCategoryForm(forms.ModelForm):
    class Meta:
        model = ExpenseCategory
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de la categoria'}),
        }


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['description', 'category', 'amount', 'date', 'payment_method', 'reference', 'notes']
        widgets = {
            'description': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Descripcion del gasto'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'reference': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Referencia'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class RegistrationForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de usuario', 'autofocus': True})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'})
    )
    password1 = forms.CharField(
        label='Contrasena',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contrasena'})
    )
    password2 = forms.CharField(
        label='Confirmar contrasena',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repetir contrasena'})
    )
    business_name = forms.CharField(
        max_length=200, label='Nombre del negocio',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Mi Negocio S.A.S.'})
    )
    business_type = forms.ChoiceField(
        choices=BusinessProfile.BUSINESS_TYPES, label='Tipo de negocio',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    nit = forms.CharField(
        max_length=20, required=False, label='NIT',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'NIT (opcional)'})
    )
    phone = forms.CharField(
        max_length=20, required=False, label='Telefono',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Telefono (opcional)'})
    )

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Este nombre de usuario ya existe.')
        return username

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Las contrasenas no coinciden.')
        return cleaned_data


class SubscriptionRequestForm(forms.Form):
    payment_method = forms.ChoiceField(
        choices=Subscription.PAYMENT_METHODS,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    payment_reference = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Referencia de pago / comprobante'})
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notas adicionales'})
    )


class CompanyUserCreateForm(forms.Form):
    """Formulario para crear un empleado de empresa."""
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de usuario'})
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'})
    )
    first_name = forms.CharField(
        max_length=150, required=False, label='Nombre',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre'})
    )
    last_name = forms.CharField(
        max_length=150, required=False, label='Apellido',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido'})
    )
    password1 = forms.CharField(
        label='Contrasena',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contrasena'})
    )
    password2 = forms.CharField(
        label='Confirmar contrasena',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repetir contrasena'})
    )
    role = forms.ChoiceField(
        choices=CompanyUser.ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    # Permisos de modulos
    can_pos = forms.BooleanField(required=False, label='POS')
    can_inventory = forms.BooleanField(required=False, label='Inventario')
    can_invoicing = forms.BooleanField(required=False, label='Facturacion')
    can_customer_tracking = forms.BooleanField(required=False, label='Seguimiento Clientes')
    can_reports = forms.BooleanField(required=False, label='Reportes')
    can_expenses = forms.BooleanField(required=False, label='Gastos')
    can_multi_pos = forms.BooleanField(required=False, label='Multi POS')
    can_accounting = forms.BooleanField(required=False, label='Contabilidad')
    can_hotel = forms.BooleanField(required=False, label='Hotel')
    can_restaurant = forms.BooleanField(required=False, label='Restaurante')
    can_parking = forms.BooleanField(required=False, label='Parqueadero')
    can_hr = forms.BooleanField(required=False, label='RRHH / Nomina')
    can_purchases = forms.BooleanField(required=False, label='Compras')

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Este nombre de usuario ya existe.')
        return username

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Las contrasenas no coinciden.')
        return cleaned_data


class CompanyUserEditForm(forms.Form):
    """Formulario para editar permisos de un empleado."""
    role = forms.ChoiceField(
        choices=CompanyUser.ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    is_active = forms.BooleanField(required=False, label='Activo')
    can_pos = forms.BooleanField(required=False, label='POS')
    can_inventory = forms.BooleanField(required=False, label='Inventario')
    can_invoicing = forms.BooleanField(required=False, label='Facturacion')
    can_customer_tracking = forms.BooleanField(required=False, label='Seguimiento Clientes')
    can_reports = forms.BooleanField(required=False, label='Reportes')
    can_expenses = forms.BooleanField(required=False, label='Gastos')
    can_multi_pos = forms.BooleanField(required=False, label='Multi POS')
    can_accounting = forms.BooleanField(required=False, label='Contabilidad')
    can_hotel = forms.BooleanField(required=False, label='Hotel')
    can_restaurant = forms.BooleanField(required=False, label='Restaurante')
    can_parking = forms.BooleanField(required=False, label='Parqueadero')
    can_hr = forms.BooleanField(required=False, label='RRHH / Nomina')
    can_purchases = forms.BooleanField(required=False, label='Compras')
