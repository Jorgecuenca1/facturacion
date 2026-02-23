from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal


class OrdenCompra(models.Model):
    ESTADO_CHOICES = [
        ('borrador', 'Borrador'),
        ('enviada', 'Enviada'),
        ('parcial', 'Parcialmente Recibida'),
        ('recibida', 'Recibida'),
        ('cancelada', 'Cancelada'),
    ]

    numero = models.CharField(max_length=20, unique=True, verbose_name='Numero')
    proveedor = models.ForeignKey(
        'pos.Supplier', on_delete=models.PROTECT,
        verbose_name='Proveedor'
    )
    fecha = models.DateField(verbose_name='Fecha')
    fecha_entrega_esperada = models.DateField(
        null=True, blank=True, verbose_name='Fecha entrega esperada'
    )
    estado = models.CharField(
        max_length=20, choices=ESTADO_CHOICES,
        default='borrador', verbose_name='Estado'
    )
    subtotal = models.DecimalField(
        max_digits=12, decimal_places=2, default=0, verbose_name='Subtotal'
    )
    impuestos = models.DecimalField(
        max_digits=12, decimal_places=2, default=0, verbose_name='Impuestos'
    )
    total = models.DecimalField(
        max_digits=12, decimal_places=2, default=0, verbose_name='Total'
    )
    observaciones = models.TextField(blank=True, verbose_name='Observaciones')
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True,
        verbose_name='Creado por'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha creacion')

    class Meta:
        verbose_name = 'Orden de Compra'
        verbose_name_plural = 'Ordenes de Compra'
        ordering = ['-created_at']

    def __str__(self):
        return f"OC-{self.numero} - {self.proveedor.name}"

    def calcular_totales(self):
        subtotal = Decimal('0')
        impuestos = Decimal('0')
        for detalle in self.detalles.all():
            detalle.subtotal = detalle.cantidad * detalle.precio_unitario
            detalle.save(update_fields=['subtotal'])
            subtotal += detalle.subtotal
            impuestos += detalle.subtotal * detalle.impuesto_porcentaje / Decimal('100')
        self.subtotal = subtotal
        self.impuestos = impuestos
        self.total = subtotal + impuestos
        self.save(update_fields=['subtotal', 'impuestos', 'total'])

    @classmethod
    def generate_numero(cls):
        last = cls.objects.order_by('-id').first()
        if last:
            try:
                last_num = int(last.numero.replace('OC-', ''))
                return f"OC-{last_num + 1:06d}"
            except (ValueError, AttributeError):
                pass
        return 'OC-000001'


class DetalleOrdenCompra(models.Model):
    orden = models.ForeignKey(
        OrdenCompra, on_delete=models.CASCADE,
        related_name='detalles', verbose_name='Orden'
    )
    producto = models.ForeignKey(
        'pos.Product', on_delete=models.PROTECT,
        verbose_name='Producto'
    )
    cantidad = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name='Cantidad'
    )
    cantidad_recibida = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Cantidad recibida'
    )
    precio_unitario = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name='Precio unitario'
    )
    impuesto_porcentaje = models.DecimalField(
        max_digits=5, decimal_places=2, default=19,
        verbose_name='% Impuesto'
    )
    subtotal = models.DecimalField(
        max_digits=12, decimal_places=2, default=0, verbose_name='Subtotal'
    )

    class Meta:
        verbose_name = 'Detalle Orden de Compra'
        verbose_name_plural = 'Detalles Orden de Compra'

    def __str__(self):
        return f"{self.producto.name} x {self.cantidad}"

    @property
    def pendiente_recibir(self):
        return self.cantidad - self.cantidad_recibida


class RecepcionCompra(models.Model):
    orden = models.ForeignKey(
        OrdenCompra, on_delete=models.PROTECT,
        related_name='recepciones', verbose_name='Orden de compra'
    )
    fecha = models.DateField(verbose_name='Fecha')
    bodega = models.ForeignKey(
        'pos.Warehouse', on_delete=models.PROTECT,
        verbose_name='Bodega'
    )
    notas = models.TextField(blank=True, verbose_name='Notas')
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True,
        verbose_name='Creado por'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha creacion')

    class Meta:
        verbose_name = 'Recepcion de Compra'
        verbose_name_plural = 'Recepciones de Compra'
        ordering = ['-created_at']

    def __str__(self):
        return f"Recepcion {self.id} - OC-{self.orden.numero}"


class DetalleRecepcion(models.Model):
    recepcion = models.ForeignKey(
        RecepcionCompra, on_delete=models.CASCADE,
        related_name='detalles', verbose_name='Recepcion'
    )
    detalle_orden = models.ForeignKey(
        DetalleOrdenCompra, on_delete=models.PROTECT,
        verbose_name='Detalle orden'
    )
    producto = models.ForeignKey(
        'pos.Product', on_delete=models.PROTECT,
        verbose_name='Producto'
    )
    cantidad_recibida = models.DecimalField(
        max_digits=12, decimal_places=2,
        verbose_name='Cantidad recibida'
    )

    class Meta:
        verbose_name = 'Detalle de Recepcion'
        verbose_name_plural = 'Detalles de Recepcion'

    def __str__(self):
        return f"{self.producto.name} x {self.cantidad_recibida}"
