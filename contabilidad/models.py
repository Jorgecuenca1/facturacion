from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from decimal import Decimal


class TipoCuenta(models.Model):
    codigo = models.CharField(max_length=10, primary_key=True, verbose_name='Codigo')
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    tipo = models.CharField(max_length=20, choices=[
        ('activo', 'Activo'),
        ('pasivo', 'Pasivo'),
        ('patrimonio', 'Patrimonio'),
        ('ingreso', 'Ingreso'),
        ('gasto', 'Gasto'),
        ('costo', 'Costo'),
    ], verbose_name='Tipo')
    naturaleza = models.CharField(max_length=10, choices=[
        ('debito', 'Debito'),
        ('credito', 'Credito'),
    ], verbose_name='Naturaleza')

    class Meta:
        verbose_name = 'Tipo de Cuenta'
        verbose_name_plural = 'Tipos de Cuenta'
        ordering = ['codigo']

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class CuentaContable(models.Model):
    codigo = models.CharField(max_length=20, unique=True, verbose_name='Codigo')
    nombre = models.CharField(max_length=200, verbose_name='Nombre')
    tipo_cuenta = models.ForeignKey(
        TipoCuenta, on_delete=models.PROTECT,
        related_name='cuentas', verbose_name='Tipo de Cuenta'
    )
    padre = models.ForeignKey(
        'self', on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='subcuentas', verbose_name='Cuenta Padre'
    )
    nivel = models.IntegerField(default=1, verbose_name='Nivel')
    es_detalle = models.BooleanField(default=True, verbose_name='Es cuenta de detalle')
    activa = models.BooleanField(default=True, verbose_name='Activa')

    class Meta:
        verbose_name = 'Cuenta Contable'
        verbose_name_plural = 'Cuentas Contables'
        ordering = ['codigo']

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class TipoDiario(models.Model):
    codigo = models.CharField(max_length=10, unique=True, verbose_name='Codigo')
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    prefijo_secuencia = models.CharField(max_length=10, blank=True, default='', verbose_name='Prefijo secuencia')
    siguiente_numero = models.IntegerField(default=1, verbose_name='Siguiente numero')

    class Meta:
        verbose_name = 'Tipo de Diario'
        verbose_name_plural = 'Tipos de Diario'
        ordering = ['codigo']

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"

    def obtener_siguiente_numero(self):
        prefijo = self.prefijo_secuencia or self.codigo
        numero = f"{prefijo}-{self.siguiente_numero:06d}"
        self.siguiente_numero += 1
        self.save(update_fields=['siguiente_numero'])
        return numero


class AsientoContable(models.Model):
    ESTADO_CHOICES = [
        ('borrador', 'Borrador'),
        ('contabilizado', 'Contabilizado'),
        ('anulado', 'Anulado'),
    ]

    numero = models.CharField(max_length=50, unique=True, verbose_name='Numero')
    tipo_diario = models.ForeignKey(
        TipoDiario, on_delete=models.PROTECT,
        related_name='asientos', verbose_name='Tipo de Diario'
    )
    fecha = models.DateField(verbose_name='Fecha')
    descripcion = models.TextField(verbose_name='Descripcion')
    total_debito = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal('0.00'),
        verbose_name='Total Debito'
    )
    total_credito = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal('0.00'),
        verbose_name='Total Credito'
    )
    esta_balanceado = models.BooleanField(default=False, verbose_name='Esta balanceado')
    estado = models.CharField(
        max_length=20, choices=ESTADO_CHOICES, default='borrador',
        verbose_name='Estado'
    )
    origen_tipo = models.CharField(max_length=50, blank=True, default='', verbose_name='Origen tipo')
    origen_id = models.IntegerField(null=True, blank=True, verbose_name='Origen ID')
    referencia = models.CharField(max_length=100, blank=True, default='', verbose_name='Referencia')
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True,
        related_name='asientos_contables', verbose_name='Creado por'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creacion')

    class Meta:
        verbose_name = 'Asiento Contable'
        verbose_name_plural = 'Asientos Contables'
        ordering = ['-fecha', '-created_at']

    def __str__(self):
        return f"{self.numero} - {self.descripcion[:50]}"

    def calcular_totales(self):
        totales = self.lineas.aggregate(
            total_debito=models.Sum('debito'),
            total_credito=models.Sum('credito')
        )
        self.total_debito = totales['total_debito'] or Decimal('0.00')
        self.total_credito = totales['total_credito'] or Decimal('0.00')
        self.esta_balanceado = self.total_debito == self.total_credito
        self.save(update_fields=['total_debito', 'total_credito', 'esta_balanceado'])

    def contabilizar(self):
        self.calcular_totales()
        if self.esta_balanceado and self.estado == 'borrador':
            self.estado = 'contabilizado'
            self.save(update_fields=['estado'])
            return True
        return False


class LineaAsiento(models.Model):
    asiento = models.ForeignKey(
        AsientoContable, on_delete=models.CASCADE,
        related_name='lineas', verbose_name='Asiento'
    )
    cuenta = models.ForeignKey(
        CuentaContable, on_delete=models.PROTECT,
        related_name='movimientos', verbose_name='Cuenta'
    )
    descripcion = models.CharField(max_length=200, blank=True, default='', verbose_name='Descripcion')
    debito = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal('0.00'),
        verbose_name='Debito'
    )
    credito = models.DecimalField(
        max_digits=15, decimal_places=2, default=Decimal('0.00'),
        verbose_name='Credito'
    )
    tercero = models.CharField(max_length=200, blank=True, default='', verbose_name='Tercero')
    numero_linea = models.IntegerField(default=1, verbose_name='Numero de linea')

    class Meta:
        verbose_name = 'Linea de Asiento'
        verbose_name_plural = 'Lineas de Asiento'
        ordering = ['numero_linea']

    def __str__(self):
        return f"L{self.numero_linea}: {self.cuenta.codigo} D:{self.debito} C:{self.credito}"

    def clean(self):
        if self.debito > 0 and self.credito > 0:
            raise ValidationError('Una linea no puede tener debito y credito al mismo tiempo.')
        if self.debito == 0 and self.credito == 0:
            raise ValidationError('Debe ingresar un valor en debito o credito.')
