from django.db import models
from django.contrib.auth.models import User
import uuid


# === PERFIL DE NEGOCIO ===

class BusinessProfile(models.Model):
    BUSINESS_TYPES = [
        ('independent', 'Independiente'),
        ('drugstore', 'Drogueria'),
        ('restaurant', 'Restaurante'),
        ('store', 'Tienda'),
        ('minimarket', 'Minimercado'),
        ('hardware', 'Ferreteria'),
        ('clothing', 'Ropa y Calzado'),
        ('bakery', 'Panaderia'),
        ('stationery', 'Papeleria'),
        ('beauty', 'Peluqueria / Salon de Belleza'),
        ('workshop', 'Taller'),
        ('other', 'Otro'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='business_profile')
    business_name = models.CharField(max_length=200, verbose_name='Nombre del negocio')
    business_type = models.CharField(max_length=20, choices=BUSINESS_TYPES, default='independent', verbose_name='Tipo de negocio')
    nit = models.CharField(max_length=20, blank=True, default='', verbose_name='NIT')
    address = models.CharField(max_length=300, blank=True, default='', verbose_name='Direccion')
    phone = models.CharField(max_length=20, blank=True, default='', verbose_name='Telefono')
    email = models.EmailField(blank=True, default='', verbose_name='Correo')

    # Modulos activos (el admin los configura)
    has_pos = models.BooleanField(default=False, verbose_name='POS activado')
    has_inventory = models.BooleanField(default=False, verbose_name='Inventario activado')
    has_invoicing = models.BooleanField(default=True, verbose_name='Facturacion activada')
    has_customer_tracking = models.BooleanField(default=False, verbose_name='Seguimiento Clientes')
    has_reports = models.BooleanField(default=False, verbose_name='Reportes/Balance')
    has_expenses = models.BooleanField(default=False, verbose_name='Gastos')
    has_multi_pos = models.BooleanField(default=False, verbose_name='Multi Punto de Venta')
    has_accounting = models.BooleanField(default=False, verbose_name='Contabilidad')
    has_hotel = models.BooleanField(default=False, verbose_name='Hotel')
    has_restaurant = models.BooleanField(default=False, verbose_name='Restaurante')
    has_parking = models.BooleanField(default=False, verbose_name='Parqueadero')
    has_hr = models.BooleanField(default=False, verbose_name='RRHH / Nomina')
    has_purchases = models.BooleanField(default=False, verbose_name='Compras')

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Perfil de Negocio'
        verbose_name_plural = 'Perfiles de Negocio'

    def __str__(self):
        return f"{self.business_name} ({self.user.username})"


# === CATEGORIAS ===

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Nombre')
    description = models.TextField(blank=True, default='', verbose_name='Descripcion')
    active = models.BooleanField(default=True, verbose_name='Activo')

    class Meta:
        verbose_name = 'Categoria'
        verbose_name_plural = 'Categorias'
        ordering = ['name']

    def __str__(self):
        return self.name


# === PROVEEDORES ===

class Supplier(models.Model):
    name = models.CharField(max_length=200, verbose_name='Nombre')
    contact_name = models.CharField(max_length=200, blank=True, default='', verbose_name='Persona de contacto')
    phone = models.CharField(max_length=20, blank=True, default='', verbose_name='Telefono')
    email = models.EmailField(blank=True, default='', verbose_name='Correo electronico')
    address = models.CharField(max_length=300, blank=True, default='', verbose_name='Direccion')
    nit = models.CharField(max_length=20, blank=True, default='', verbose_name='NIT')
    active = models.BooleanField(default=True, verbose_name='Activo')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Proveedor'
        verbose_name_plural = 'Proveedores'
        ordering = ['name']

    def __str__(self):
        return self.name


# === CLIENTES ===

class Customer(models.Model):
    IDENTIFICATION_TYPES = [
        ('1', 'Registro civil'),
        ('2', 'Tarjeta de identidad'),
        ('3', 'Cedula ciudadania'),
        ('4', 'Tarjeta de extranjeria'),
        ('5', 'Cedula de extranjeria'),
        ('6', 'NIT'),
        ('7', 'Pasaporte'),
        ('8', 'Documento de identificacion extranjero'),
        ('9', 'PEP'),
        ('10', 'NIT otro pais'),
        ('11', 'NUIP'),
    ]

    LEGAL_ORGANIZATION_TYPES = [
        ('1', 'Persona Juridica'),
        ('2', 'Persona Natural'),
    ]

    TRIBUTE_TYPES = [
        ('21', 'No responsable de IVA'),
        ('ZA', 'IVA'),
        ('ZZ', 'No aplica'),
    ]

    identification_document_id = models.CharField(
        max_length=2, choices=IDENTIFICATION_TYPES, default='3',
        verbose_name='Tipo de documento'
    )
    identification = models.CharField(max_length=20, unique=True, verbose_name='Numero de identificacion')
    dv = models.CharField(max_length=1, blank=True, default='', verbose_name='Digito de verificacion')
    company = models.CharField(max_length=200, blank=True, default='', verbose_name='Razon social')
    trade_name = models.CharField(max_length=200, blank=True, default='', verbose_name='Nombre comercial')
    names = models.CharField(max_length=200, verbose_name='Nombres')
    address = models.CharField(max_length=300, blank=True, default='', verbose_name='Direccion')
    email = models.EmailField(blank=True, default='', verbose_name='Correo electronico')
    phone = models.CharField(max_length=20, blank=True, default='', verbose_name='Telefono')
    legal_organization_id = models.CharField(
        max_length=2, choices=LEGAL_ORGANIZATION_TYPES, default='2',
        verbose_name='Tipo de organizacion'
    )
    tribute_id = models.CharField(
        max_length=2, choices=TRIBUTE_TYPES, default='21',
        verbose_name='Tributo'
    )
    municipality_id = models.IntegerField(default=980, verbose_name='Municipio ID')

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['names']

    def __str__(self):
        return f"{self.names} ({self.identification})"

    def to_factus_dict(self):
        data = {
            'identification_document_id': self.identification_document_id,
            'identification': self.identification,
            'names': self.names,
            'address': self.address,
            'email': self.email,
            'phone': self.phone,
            'legal_organization_id': self.legal_organization_id,
            'tribute_id': self.tribute_id,
            'municipality_id': str(self.municipality_id),
        }
        if self.dv:
            data['dv'] = self.dv
        if self.company:
            data['company'] = self.company
        if self.trade_name:
            data['trade_name'] = self.trade_name
        return data


# === PRODUCTOS ===

class Product(models.Model):
    TAX_RATES = [
        ('0.00', '0% - Exento'),
        ('5.00', '5%'),
        ('19.00', '19%'),
    ]

    TRIBUTE_TYPES = [
        (1, 'IVA'),
        (4, 'INC'),
        (3, 'ICA'),
    ]

    code_reference = models.CharField(max_length=50, unique=True, verbose_name='Codigo de referencia')
    name = models.CharField(max_length=300, verbose_name='Nombre del producto')
    price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Precio (IVA incluido)')
    cost_price = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Precio de costo')
    tax_rate = models.CharField(max_length=5, choices=TAX_RATES, default='19.00', verbose_name='Tasa de impuesto')
    unit_measure_id = models.IntegerField(default=70, verbose_name='Unidad de medida ID')
    standard_code_id = models.IntegerField(default=1, verbose_name='Codigo estandar ID')
    is_excluded = models.BooleanField(default=False, verbose_name='Excluido de IVA')
    tribute_id = models.IntegerField(choices=TRIBUTE_TYPES, default=1, verbose_name='Tributo')
    active = models.BooleanField(default=True, verbose_name='Activo')
    barcode = models.CharField(max_length=50, blank=True, default='', verbose_name='Codigo de barras')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='products', verbose_name='Categoria')
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name='products', verbose_name='Proveedor')
    stock_quantity = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Stock actual')
    min_stock = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Stock minimo')

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - ${self.price}"

    @property
    def stock_status(self):
        if self.stock_quantity <= 0:
            return 'out'
        elif self.stock_quantity <= self.min_stock:
            return 'low'
        return 'ok'

    @property
    def profit_margin(self):
        if self.cost_price and self.cost_price > 0:
            return ((self.price - self.cost_price) / self.cost_price) * 100
        return 0

    def to_factus_dict(self, quantity=1, discount_rate=0):
        return {
            'code_reference': self.code_reference,
            'name': self.name,
            'quantity': quantity,
            'discount_rate': discount_rate,
            'price': float(self.price),
            'tax_rate': self.tax_rate,
            'unit_measure_id': self.unit_measure_id,
            'standard_code_id': self.standard_code_id,
            'is_excluded': 1 if self.is_excluded else 0,
            'tribute_id': self.tribute_id,
            'withholding_taxes': [],
        }


# === BODEGAS ===

class Warehouse(models.Model):
    name = models.CharField(max_length=100, verbose_name='Nombre')
    address = models.CharField(max_length=300, blank=True, default='', verbose_name='Direccion')
    is_default = models.BooleanField(default=False, verbose_name='Bodega principal')
    active = models.BooleanField(default=True, verbose_name='Activo')

    class Meta:
        verbose_name = 'Bodega'
        verbose_name_plural = 'Bodegas'
        ordering = ['name']

    def __str__(self):
        return self.name


# === STOCK POR BODEGA ===

class ProductStock(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stocks', verbose_name='Producto')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='stocks', verbose_name='Bodega')
    quantity = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Cantidad')
    min_stock = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Stock minimo')

    class Meta:
        verbose_name = 'Stock de Producto'
        verbose_name_plural = 'Stock de Productos'
        unique_together = ['product', 'warehouse']

    def __str__(self):
        return f"{self.product.name} - {self.warehouse.name}: {self.quantity}"


# === MOVIMIENTOS DE INVENTARIO ===

class StockMovement(models.Model):
    MOVEMENT_TYPES = [
        ('in', 'Entrada'),
        ('out', 'Salida'),
        ('transfer', 'Transferencia'),
        ('adjustment', 'Ajuste'),
        ('sale', 'Venta'),
    ]

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='movements', verbose_name='Producto')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT, verbose_name='Bodega origen')
    warehouse_destination = models.ForeignKey(Warehouse, on_delete=models.PROTECT, null=True, blank=True, related_name='transfers_in', verbose_name='Bodega destino')
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES, verbose_name='Tipo de movimiento')
    quantity = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Cantidad')
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Costo unitario')
    reference = models.CharField(max_length=100, blank=True, default='', verbose_name='Referencia')
    notes = models.TextField(blank=True, default='', verbose_name='Notas')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Creado por')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Movimiento de Inventario'
        verbose_name_plural = 'Movimientos de Inventario'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_movement_type_display()} - {self.product.name}: {self.quantity}"


# === PUNTOS DE VENTA ===

class POSStation(models.Model):
    name = models.CharField(max_length=100, verbose_name='Nombre del punto')
    code = models.CharField(max_length=20, unique=True, verbose_name='Codigo')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT, verbose_name='Bodega asignada')
    is_active = models.BooleanField(default=True, verbose_name='Activo')

    class Meta:
        verbose_name = 'Punto de Venta'
        verbose_name_plural = 'Puntos de Venta'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


# === SESIONES DE CAJA ===

class POSSession(models.Model):
    STATUS_CHOICES = [
        ('open', 'Abierta'),
        ('closed', 'Cerrada'),
    ]

    station = models.ForeignKey(POSStation, on_delete=models.PROTECT, related_name='sessions', verbose_name='Punto de venta')
    user = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name='Cajero')
    opening_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Monto apertura')
    closing_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name='Monto cierre')
    total_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Total ventas')
    total_cash_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Ventas en efectivo')
    total_card_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Ventas con tarjeta')
    total_transfer_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Ventas transferencia')
    expected_cash = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Efectivo esperado')
    difference = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Diferencia')
    invoices_count = models.IntegerField(default=0, verbose_name='Cantidad facturas')
    opened_at = models.DateTimeField(auto_now_add=True, verbose_name='Apertura')
    closed_at = models.DateTimeField(null=True, blank=True, verbose_name='Cierre')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open', verbose_name='Estado')
    notes = models.TextField(blank=True, default='', verbose_name='Notas')

    class Meta:
        verbose_name = 'Sesion de Caja'
        verbose_name_plural = 'Sesiones de Caja'
        ordering = ['-opened_at']

    def __str__(self):
        return f"{self.station.name} - {self.user.username}"


# === FACTURAS ===

class Invoice(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('validated', 'Validada'),
        ('error', 'Error'),
        ('local', 'Local (sin electronica)'),
    ]

    PAYMENT_FORM_CHOICES = [
        ('1', 'Contado'),
        ('2', 'Credito'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('10', 'Efectivo'),
        ('42', 'Consignacion'),
        ('47', 'Transferencia'),
        ('48', 'Tarjeta Credito'),
        ('49', 'Tarjeta Debito'),
        ('ZZZ', 'Otro'),
    ]

    reference_code = models.CharField(max_length=50, unique=True, verbose_name='Codigo de referencia')
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, null=True, blank=True, verbose_name='Cliente')
    is_electronic = models.BooleanField(default=True, verbose_name='Factura electronica')
    factus_number = models.CharField(max_length=50, blank=True, default='', verbose_name='Numero Factus')
    factus_id = models.IntegerField(null=True, blank=True, verbose_name='ID Factus')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Estado')
    payment_form = models.CharField(max_length=1, choices=PAYMENT_FORM_CHOICES, default='1', verbose_name='Forma de pago')
    payment_method_code = models.CharField(max_length=5, choices=PAYMENT_METHOD_CHOICES, default='10', verbose_name='Metodo de pago')
    payment_due_date = models.DateField(null=True, blank=True, verbose_name='Fecha de vencimiento')
    observation = models.TextField(max_length=250, blank=True, default='', verbose_name='Observacion')
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Subtotal')
    tax_total = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Total impuestos')
    discount_total = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Total descuentos')
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Total')
    factus_response = models.JSONField(null=True, blank=True, verbose_name='Respuesta Factus')
    pos_station = models.ForeignKey(POSStation, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Punto de venta')
    pos_session = models.ForeignKey(POSSession, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Sesion de caja')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='invoices_created', verbose_name='Creado por')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creacion')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Fecha de actualizacion')

    class Meta:
        verbose_name = 'Factura'
        verbose_name_plural = 'Facturas'
        ordering = ['-created_at']

    def __str__(self):
        return f"Factura {self.factus_number or self.reference_code}"

    @staticmethod
    def generate_reference_code():
        return f"POS-{uuid.uuid4().hex[:8].upper()}"


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items', verbose_name='Factura')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, null=True, blank=True, verbose_name='Producto')
    custom_name = models.CharField(max_length=200, blank=True, default='', verbose_name='Nombre personalizado')
    quantity = models.IntegerField(default=1, verbose_name='Cantidad')
    price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Precio unitario')
    discount_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='% Descuento')
    tax_rate = models.CharField(max_length=5, verbose_name='Tasa de impuesto')
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Subtotal')

    class Meta:
        verbose_name = 'Item de factura'
        verbose_name_plural = 'Items de factura'

    @property
    def item_name(self):
        return self.product.name if self.product else self.custom_name

    def __str__(self):
        name = self.product.name if self.product else self.custom_name
        return f"{name} x {self.quantity}"


# === NOTAS CREDITO ===

class CreditNote(models.Model):
    CORRECTION_CONCEPTS = [
        ('1', 'Devolucion parcial de bienes'),
        ('2', 'Anulacion de factura electronica'),
        ('3', 'Rebaja o descuento parcial o total'),
        ('4', 'Ajuste de precio'),
        ('5', 'Descuento comercial por pronto pago'),
        ('6', 'Descuento comercial por volumen de ventas'),
    ]

    CUSTOMIZATION_TYPES = [
        ('20', 'Nota Credito que referencia factura electronica'),
        ('22', 'Nota Credito sin referencia a factura'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('validated', 'Validada'),
        ('error', 'Error'),
    ]

    reference_code = models.CharField(max_length=50, unique=True, verbose_name='Codigo de referencia')
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, null=True, blank=True, related_name='credit_notes', verbose_name='Factura asociada')
    correction_concept_code = models.CharField(max_length=1, choices=CORRECTION_CONCEPTS, default='2', verbose_name='Concepto de correccion')
    customization_id = models.CharField(max_length=2, choices=CUSTOMIZATION_TYPES, default='20', verbose_name='Tipo de nota credito')
    factus_number = models.CharField(max_length=50, blank=True, default='', verbose_name='Numero Factus')
    factus_id = models.IntegerField(null=True, blank=True, verbose_name='ID Factus')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Estado')
    observation = models.TextField(max_length=250, blank=True, default='', verbose_name='Observacion')
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Total')
    factus_response = models.JSONField(null=True, blank=True, verbose_name='Respuesta Factus')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creacion')

    class Meta:
        verbose_name = 'Nota Credito'
        verbose_name_plural = 'Notas Credito'
        ordering = ['-created_at']

    def __str__(self):
        return f"NC {self.factus_number or self.reference_code}"

    @staticmethod
    def generate_reference_code():
        return f"NC-{uuid.uuid4().hex[:8].upper()}"


# === SEGUIMIENTO DE CLIENTES ===

class CustomerInteraction(models.Model):
    INTERACTION_TYPES = [
        ('call', 'Llamada'),
        ('email', 'Correo'),
        ('visit', 'Visita'),
        ('whatsapp', 'WhatsApp'),
        ('note', 'Nota interna'),
        ('complaint', 'Queja/Reclamo'),
        ('followup', 'Seguimiento'),
    ]

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='interactions', verbose_name='Cliente')
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPES, verbose_name='Tipo')
    subject = models.CharField(max_length=200, verbose_name='Asunto')
    notes = models.TextField(blank=True, default='', verbose_name='Notas')
    next_followup = models.DateField(null=True, blank=True, verbose_name='Proximo seguimiento')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Creado por')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Interaccion con Cliente'
        verbose_name_plural = 'Interacciones con Clientes'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.customer.names} - {self.subject}"


# === GASTOS ===

class ExpenseCategory(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Nombre')

    class Meta:
        verbose_name = 'Categoria de Gasto'
        verbose_name_plural = 'Categorias de Gastos'
        ordering = ['name']

    def __str__(self):
        return self.name


class Expense(models.Model):
    PAYMENT_METHODS = [
        ('cash', 'Efectivo'),
        ('transfer', 'Transferencia'),
        ('card', 'Tarjeta'),
        ('nequi', 'Nequi'),
        ('daviplata', 'Daviplata'),
        ('other', 'Otro'),
    ]

    description = models.CharField(max_length=300, verbose_name='Descripcion')
    category = models.ForeignKey(ExpenseCategory, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Categoria')
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Monto')
    date = models.DateField(verbose_name='Fecha')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default='cash', verbose_name='Metodo de pago')
    reference = models.CharField(max_length=100, blank=True, default='', verbose_name='Referencia')
    notes = models.TextField(blank=True, default='', verbose_name='Notas')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Creado por')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Gasto'
        verbose_name_plural = 'Gastos'
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.description} - ${self.amount}"


# === PLANES Y SUSCRIPCIONES ===

class ModulePlan(models.Model):
    MODULE_CODES = [
        ('pos', 'Punto de Venta'),
        ('inventory', 'Inventario'),
        ('invoicing', 'Facturacion'),
        ('customer_tracking', 'Seguimiento de Clientes'),
        ('reports', 'Reportes y Balance'),
        ('expenses', 'Gestion de Gastos'),
        ('multi_pos', 'Multi Punto de Venta'),
        ('accounting', 'Contabilidad'),
        ('hotel', 'Gestion Hotelera'),
        ('restaurant', 'Restaurante'),
        ('parking', 'Parqueadero'),
        ('hr', 'Recursos Humanos / Nomina'),
        ('purchases', 'Compras'),
    ]

    name = models.CharField(max_length=100, verbose_name='Nombre del modulo')
    code = models.CharField(max_length=30, unique=True, verbose_name='Codigo')
    description = models.TextField(blank=True, default='', verbose_name='Descripcion')
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Precio mensual')
    is_free = models.BooleanField(default=False, verbose_name='Gratuito')
    active = models.BooleanField(default=True, verbose_name='Activo')
    icon = models.CharField(max_length=50, default='bi-box', verbose_name='Icono Bootstrap')

    class Meta:
        verbose_name = 'Plan de Modulo'
        verbose_name_plural = 'Planes de Modulos'
        ordering = ['name']

    def __str__(self):
        if self.is_free:
            return f"{self.name} - GRATIS"
        return f"{self.name} - ${self.monthly_price}/mes"


class Subscription(models.Model):
    STATUS_CHOICES = [
        ('active', 'Activa'),
        ('expired', 'Expirada'),
        ('cancelled', 'Cancelada'),
        ('pending', 'Pendiente de pago'),
    ]

    PAYMENT_METHODS = [
        ('transfer', 'Transferencia bancaria'),
        ('cash', 'Efectivo'),
        ('card', 'Tarjeta'),
        ('nequi', 'Nequi'),
        ('daviplata', 'Daviplata'),
        ('other', 'Otro'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscriptions', verbose_name='Usuario')
    module = models.ForeignKey(ModulePlan, on_delete=models.PROTECT, verbose_name='Modulo')
    start_date = models.DateField(verbose_name='Fecha inicio')
    end_date = models.DateField(verbose_name='Fecha fin')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Estado')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, blank=True, default='', verbose_name='Metodo de pago')
    payment_reference = models.CharField(max_length=100, blank=True, default='', verbose_name='Referencia de pago')
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Monto pagado')
    notes = models.TextField(blank=True, default='', verbose_name='Notas')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Suscripcion'
        verbose_name_plural = 'Suscripciones'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.module.name} ({self.get_status_display()})"


# === USUARIOS DE EMPRESA ===

class CompanyUser(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Administrador'),
        ('employee', 'Empleado'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='company_user')
    company = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE, related_name='employees')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee', verbose_name='Rol')

    # Permisos por modulo (subconjunto de lo que la empresa compro)
    can_pos = models.BooleanField(default=False, verbose_name='POS')
    can_inventory = models.BooleanField(default=False, verbose_name='Inventario')
    can_invoicing = models.BooleanField(default=False, verbose_name='Facturacion')
    can_customer_tracking = models.BooleanField(default=False, verbose_name='Seguimiento Clientes')
    can_reports = models.BooleanField(default=False, verbose_name='Reportes')
    can_expenses = models.BooleanField(default=False, verbose_name='Gastos')
    can_multi_pos = models.BooleanField(default=False, verbose_name='Multi POS')
    can_accounting = models.BooleanField(default=False, verbose_name='Contabilidad')
    can_hotel = models.BooleanField(default=False, verbose_name='Hotel')
    can_restaurant = models.BooleanField(default=False, verbose_name='Restaurante')
    can_parking = models.BooleanField(default=False, verbose_name='Parqueadero')
    can_hr = models.BooleanField(default=False, verbose_name='RRHH / Nomina')
    can_purchases = models.BooleanField(default=False, verbose_name='Compras')

    is_active = models.BooleanField(default=True, verbose_name='Activo')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Usuario de Empresa'
        verbose_name_plural = 'Usuarios de Empresa'
        unique_together = ['user', 'company']

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()}) - {self.company.business_name}"
