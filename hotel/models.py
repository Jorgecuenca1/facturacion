from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal
import uuid


class TipoHabitacion(models.Model):
    nombre = models.CharField(max_length=50, verbose_name='Nombre')
    precio_por_noche = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Precio por noche')
    descripcion = models.TextField(blank=True, default='', verbose_name='Descripcion')
    capacidad_personas = models.PositiveIntegerField(default=1, verbose_name='Capacidad de personas')

    class Meta:
        verbose_name = 'Tipo de Habitacion'
        verbose_name_plural = 'Tipos de Habitacion'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Habitacion(models.Model):
    ESTADO_CHOICES = [
        ('disponible', 'Disponible'),
        ('ocupada', 'Ocupada'),
        ('mantenimiento', 'En Mantenimiento'),
        ('limpieza', 'En Limpieza'),
    ]

    numero = models.CharField(max_length=10, unique=True, verbose_name='Numero')
    tipo = models.ForeignKey(TipoHabitacion, on_delete=models.CASCADE, verbose_name='Tipo')
    piso = models.PositiveIntegerField(verbose_name='Piso')
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='disponible', verbose_name='Estado')
    activa = models.BooleanField(default=True, verbose_name='Activa')

    class Meta:
        verbose_name = 'Habitacion'
        verbose_name_plural = 'Habitaciones'
        ordering = ['numero']

    def __str__(self):
        return f"Hab. {self.numero}"


class Huesped(models.Model):
    TIPO_DOCUMENTO_CHOICES = [
        ('CC', 'Cedula de Ciudadania'),
        ('TI', 'Tarjeta de Identidad'),
        ('CE', 'Cedula de Extranjeria'),
        ('PA', 'Pasaporte'),
        ('NIT', 'NIT'),
    ]

    customer = models.ForeignKey(
        'pos.Customer', on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Cliente POS'
    )
    nombre = models.CharField(max_length=200, verbose_name='Nombre completo')
    documento = models.CharField(max_length=50, verbose_name='Documento')
    tipo_documento = models.CharField(
        max_length=5, choices=TIPO_DOCUMENTO_CHOICES, default='CC',
        verbose_name='Tipo de documento'
    )
    telefono = models.CharField(max_length=20, blank=True, default='', verbose_name='Telefono')
    email = models.EmailField(blank=True, default='', verbose_name='Correo electronico')

    class Meta:
        verbose_name = 'Huesped'
        verbose_name_plural = 'Huespedes'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Reserva(models.Model):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
        ('checkin', 'Check-in Realizado'),
    ]

    numero_reserva = models.CharField(max_length=20, unique=True, verbose_name='Numero de reserva')
    huesped = models.ForeignKey(Huesped, on_delete=models.CASCADE, verbose_name='Huesped')
    habitacion = models.ForeignKey(Habitacion, on_delete=models.CASCADE, verbose_name='Habitacion')
    fecha_entrada = models.DateField(verbose_name='Fecha de entrada')
    fecha_salida = models.DateField(verbose_name='Fecha de salida')
    numero_huespedes = models.PositiveIntegerField(default=1, verbose_name='Numero de huespedes')
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente', verbose_name='Estado')
    precio_total = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Precio total'
    )
    observaciones = models.TextField(blank=True, default='', verbose_name='Observaciones')
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Creado por'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creacion')

    class Meta:
        verbose_name = 'Reserva'
        verbose_name_plural = 'Reservas'
        ordering = ['-created_at']

    def __str__(self):
        return f"Reserva {self.numero_reserva}"

    @property
    def noches(self):
        if self.fecha_salida and self.fecha_entrada:
            return (self.fecha_salida - self.fecha_entrada).days
        return 0

    def save(self, *args, **kwargs):
        if not self.precio_total and self.habitacion and self.noches > 0:
            self.precio_total = self.habitacion.tipo.precio_por_noche * self.noches
        super().save(*args, **kwargs)

    @classmethod
    def generate_numero(cls):
        return f"RES-{uuid.uuid4().hex[:8].upper()}"


class Hospedaje(models.Model):
    ESTADO_CHOICES = [
        ('en_curso', 'En Curso'),
        ('finalizada', 'Finalizada'),
    ]

    numero_hospedaje = models.CharField(max_length=20, unique=True, verbose_name='Numero de hospedaje')
    reserva = models.ForeignKey(
        Reserva, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Reserva'
    )
    huesped = models.ForeignKey(Huesped, on_delete=models.CASCADE, verbose_name='Huesped')
    habitacion = models.ForeignKey(Habitacion, on_delete=models.CASCADE, verbose_name='Habitacion')
    fecha_checkin = models.DateTimeField(verbose_name='Fecha check-in')
    fecha_checkout = models.DateTimeField(null=True, blank=True, verbose_name='Fecha check-out')
    precio_total = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, verbose_name='Precio total hospedaje'
    )
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='en_curso', verbose_name='Estado')
    observaciones = models.TextField(blank=True, default='', verbose_name='Observaciones')
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Creado por'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creacion')

    class Meta:
        verbose_name = 'Hospedaje'
        verbose_name_plural = 'Hospedajes'
        ordering = ['-created_at']

    def __str__(self):
        return f"Hospedaje {self.numero_hospedaje}"

    @property
    def total_consumos(self):
        return self.consumos.aggregate(
            total=models.Sum('subtotal')
        )['total'] or Decimal('0')

    @property
    def total_pagos(self):
        return self.pagos.aggregate(
            total=models.Sum('monto')
        )['total'] or Decimal('0')

    @property
    def saldo_pendiente(self):
        total = self.precio_total + self.total_consumos
        return total - self.total_pagos

    @classmethod
    def generate_numero(cls):
        return f"HOS-{uuid.uuid4().hex[:8].upper()}"


class ConsumoHabitacion(models.Model):
    hospedaje = models.ForeignKey(
        Hospedaje, on_delete=models.CASCADE, related_name='consumos', verbose_name='Hospedaje'
    )
    producto = models.ForeignKey(
        'pos.Product', on_delete=models.CASCADE, verbose_name='Producto'
    )
    cantidad = models.PositiveIntegerField(verbose_name='Cantidad')
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Precio unitario')
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Subtotal')
    fecha = models.DateTimeField(auto_now_add=True, verbose_name='Fecha')
    registrado_por = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Registrado por'
    )

    class Meta:
        verbose_name = 'Consumo de Habitacion'
        verbose_name_plural = 'Consumos de Habitacion'
        ordering = ['-fecha']

    def __str__(self):
        return f"{self.producto} x{self.cantidad} - Hab. {self.hospedaje.habitacion.numero}"


class PagoHotel(models.Model):
    METODO_PAGO_CHOICES = [
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
        ('nequi', 'Nequi'),
    ]

    hospedaje = models.ForeignKey(
        Hospedaje, on_delete=models.CASCADE, related_name='pagos', verbose_name='Hospedaje'
    )
    monto = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Monto')
    metodo_pago = models.CharField(
        max_length=20, choices=METODO_PAGO_CHOICES, verbose_name='Metodo de pago'
    )
    referencia = models.CharField(max_length=100, blank=True, default='', verbose_name='Referencia')
    fecha = models.DateTimeField(auto_now_add=True, verbose_name='Fecha')
    registrado_por = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Registrado por'
    )

    class Meta:
        verbose_name = 'Pago de Hotel'
        verbose_name_plural = 'Pagos de Hotel'
        ordering = ['-fecha']

    def __str__(self):
        return f"Pago ${self.monto} - {self.get_metodo_pago_display()}"
