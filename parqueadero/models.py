import uuid
from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class TipoVehiculo(models.Model):
    nombre = models.CharField(max_length=50, verbose_name='Nombre')
    tarifa_hora = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Tarifa por hora')
    tarifa_dia = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Tarifa por dia')
    tarifa_mes = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Tarifa mensual')

    class Meta:
        verbose_name = 'Tipo de Vehiculo'
        verbose_name_plural = 'Tipos de Vehiculo'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} - ${self.tarifa_hora}/h"


class Vehiculo(models.Model):
    placa = models.CharField(max_length=10, unique=True, verbose_name='Placa')
    tipo = models.ForeignKey(TipoVehiculo, on_delete=models.PROTECT, verbose_name='Tipo de vehiculo')
    marca = models.CharField(max_length=50, blank=True, default='', verbose_name='Marca')
    color = models.CharField(max_length=30, blank=True, default='', verbose_name='Color')
    propietario = models.ForeignKey(
        'pos.Customer', on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Propietario', related_name='vehiculos'
    )
    telefono = models.CharField(max_length=20, blank=True, default='', verbose_name='Telefono')

    class Meta:
        verbose_name = 'Vehiculo'
        verbose_name_plural = 'Vehiculos'
        ordering = ['placa']

    def __str__(self):
        return f"{self.placa} - {self.tipo.nombre}"


class EspacioParqueadero(models.Model):
    ESTADO_CHOICES = [
        ('libre', 'Libre'),
        ('ocupado', 'Ocupado'),
        ('reservado', 'Reservado'),
        ('mantenimiento', 'Mantenimiento'),
    ]

    numero = models.CharField(max_length=10, unique=True, verbose_name='Numero')
    nivel = models.CharField(max_length=10, blank=True, default='', verbose_name='Nivel')
    tipo_vehiculo = models.ForeignKey(
        TipoVehiculo, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Tipo de vehiculo', related_name='espacios'
    )
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='libre', verbose_name='Estado')
    activo = models.BooleanField(default=True, verbose_name='Activo')

    class Meta:
        verbose_name = 'Espacio de Parqueadero'
        verbose_name_plural = 'Espacios de Parqueadero'
        ordering = ['numero']

    def __str__(self):
        nivel_str = f" (Nivel {self.nivel})" if self.nivel else ""
        return f"Espacio {self.numero}{nivel_str} - {self.get_estado_display()}"


class TicketParqueadero(models.Model):
    ESTADO_CHOICES = [
        ('activo', 'Activo'),
        ('cerrado', 'Cerrado'),
        ('cancelado', 'Cancelado'),
    ]

    numero_ticket = models.CharField(max_length=20, unique=True, verbose_name='Numero de ticket')
    vehiculo = models.ForeignKey(
        Vehiculo, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Vehiculo', related_name='tickets'
    )
    placa = models.CharField(max_length=10, verbose_name='Placa')
    tipo_vehiculo = models.ForeignKey(
        TipoVehiculo, on_delete=models.PROTECT, verbose_name='Tipo de vehiculo'
    )
    espacio = models.ForeignKey(
        EspacioParqueadero, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Espacio', related_name='tickets'
    )
    entrada = models.DateTimeField(auto_now_add=True, verbose_name='Entrada')
    salida = models.DateTimeField(null=True, blank=True, verbose_name='Salida')
    horas = models.DecimalField(max_digits=6, decimal_places=2, default=0, verbose_name='Horas')
    valor = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Valor')
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='activo', verbose_name='Estado')
    observaciones = models.TextField(blank=True, default='', verbose_name='Observaciones')
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Creado por'
    )

    class Meta:
        verbose_name = 'Ticket de Parqueadero'
        verbose_name_plural = 'Tickets de Parqueadero'
        ordering = ['-entrada']

    def __str__(self):
        return f"Ticket {self.numero_ticket} - {self.placa}"

    def calcular_valor(self):
        """Calcula el valor del ticket basado en las horas transcurridas."""
        ahora = self.salida if self.salida else timezone.now()
        diferencia = ahora - self.entrada
        total_seconds = diferencia.total_seconds()
        horas = Decimal(str(total_seconds / 3600))
        # Minimo 1 hora
        if horas < 1:
            horas = Decimal('1')
        else:
            # Redondear hacia arriba a la hora siguiente
            import math
            horas = Decimal(str(math.ceil(float(horas))))
        valor = horas * self.tipo_vehiculo.tarifa_hora
        return horas, valor

    @classmethod
    def generate_numero(cls):
        """Genera un numero de ticket unico."""
        prefix = timezone.now().strftime('%Y%m%d')
        random_part = uuid.uuid4().hex[:6].upper()
        return f"TK-{prefix}-{random_part}"


class AbonoMensual(models.Model):
    vehiculo = models.ForeignKey(
        Vehiculo, on_delete=models.CASCADE, verbose_name='Vehiculo',
        related_name='abonos'
    )
    espacio = models.ForeignKey(
        EspacioParqueadero, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Espacio asignado', related_name='abonos'
    )
    mes = models.DateField(verbose_name='Mes')
    valor = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Valor')
    pagado = models.BooleanField(default=False, verbose_name='Pagado')
    fecha_pago = models.DateTimeField(null=True, blank=True, verbose_name='Fecha de pago')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creacion')

    class Meta:
        verbose_name = 'Abono Mensual'
        verbose_name_plural = 'Abonos Mensuales'
        ordering = ['-mes']

    def __str__(self):
        estado = "Pagado" if self.pagado else "Pendiente"
        return f"{self.vehiculo.placa} - {self.mes.strftime('%B %Y')} - {estado}"
