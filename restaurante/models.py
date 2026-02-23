from django.db import models
from django.contrib.auth.models import User
import uuid
from django.utils import timezone


class Mesa(models.Model):
    ESTADO_CHOICES = [
        ('disponible', 'Disponible'),
        ('ocupada', 'Ocupada'),
        ('reservada', 'Reservada'),
    ]

    numero = models.CharField(max_length=10, unique=True, verbose_name='Numero')
    capacidad = models.PositiveIntegerField(default=4, verbose_name='Capacidad')
    ubicacion = models.CharField(max_length=50, blank=True, default='', verbose_name='Ubicacion')
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='disponible', verbose_name='Estado')
    activa = models.BooleanField(default=True, verbose_name='Activa')

    class Meta:
        verbose_name = 'Mesa'
        verbose_name_plural = 'Mesas'
        ordering = ['numero']

    def __str__(self):
        return f"Mesa {self.numero}"


class CategoriaMenu(models.Model):
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    descripcion = models.TextField(blank=True, default='', verbose_name='Descripcion')
    orden = models.IntegerField(default=0, verbose_name='Orden')
    activa = models.BooleanField(default=True, verbose_name='Activa')

    class Meta:
        verbose_name = 'Categoria del Menu'
        verbose_name_plural = 'Categorias del Menu'
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class ItemMenu(models.Model):
    producto = models.ForeignKey(
        'pos.Product', on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Producto POS'
    )
    nombre = models.CharField(max_length=200, verbose_name='Nombre')
    descripcion = models.TextField(blank=True, default='', verbose_name='Descripcion')
    precio = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Precio')
    categoria = models.ForeignKey(
        CategoriaMenu, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='items', verbose_name='Categoria'
    )
    disponible = models.BooleanField(default=True, verbose_name='Disponible')
    tiempo_preparacion = models.IntegerField(
        default=15, verbose_name='Tiempo de preparacion',
        help_text='Minutos'
    )

    class Meta:
        verbose_name = 'Item del Menu'
        verbose_name_plural = 'Items del Menu'
        ordering = ['categoria__orden', 'nombre']

    def __str__(self):
        return self.nombre


class Orden(models.Model):
    ESTADO_CHOICES = [
        ('abierta', 'Abierta'),
        ('preparando', 'Preparando'),
        ('servida', 'Servida'),
        ('cerrada', 'Cerrada'),
        ('cancelada', 'Cancelada'),
    ]

    numero_orden = models.CharField(max_length=20, unique=True, verbose_name='Numero de orden')
    mesa = models.ForeignKey(
        Mesa, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Mesa'
    )
    cliente = models.ForeignKey(
        'pos.Customer', on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Cliente'
    )
    mesero = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True,
        verbose_name='Mesero'
    )
    estado = models.CharField(
        max_length=12, choices=ESTADO_CHOICES, default='abierta',
        verbose_name='Estado'
    )
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Subtotal')
    impuestos = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Impuestos')
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Total')
    propina = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Propina')
    observaciones = models.TextField(blank=True, default='', verbose_name='Observaciones')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creacion')

    class Meta:
        verbose_name = 'Orden'
        verbose_name_plural = 'Ordenes'
        ordering = ['-created_at']

    def __str__(self):
        return f"Orden {self.numero_orden}"

    def calcular_totales(self):
        detalles = self.detalles.exclude(estado='cancelado')
        self.subtotal = sum(d.subtotal for d in detalles)
        self.impuestos = 0
        self.total = self.subtotal + self.impuestos + self.propina
        self.save(update_fields=['subtotal', 'impuestos', 'total'])

    @classmethod
    def generate_numero(cls):
        today = timezone.now().strftime('%Y%m%d')
        last = cls.objects.filter(numero_orden__startswith=f'ORD-{today}').order_by('-numero_orden').first()
        if last:
            try:
                last_seq = int(last.numero_orden.split('-')[-1])
                seq = last_seq + 1
            except (ValueError, IndexError):
                seq = 1
        else:
            seq = 1
        return f"ORD-{today}-{seq:04d}"


class DetalleOrden(models.Model):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('preparando', 'Preparando'),
        ('listo', 'Listo'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]

    orden = models.ForeignKey(
        Orden, on_delete=models.CASCADE, related_name='detalles',
        verbose_name='Orden'
    )
    item_menu = models.ForeignKey(
        ItemMenu, on_delete=models.PROTECT,
        verbose_name='Item del menu'
    )
    cantidad = models.PositiveIntegerField(default=1, verbose_name='Cantidad')
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Precio unitario')
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Subtotal')
    estado = models.CharField(
        max_length=12, choices=ESTADO_CHOICES, default='pendiente',
        verbose_name='Estado'
    )
    notas = models.CharField(max_length=200, blank=True, default='', verbose_name='Notas')

    class Meta:
        verbose_name = 'Detalle de Orden'
        verbose_name_plural = 'Detalles de Orden'

    def __str__(self):
        return f"{self.item_menu.nombre} x{self.cantidad}"

    def save(self, *args, **kwargs):
        self.subtotal = self.precio_unitario * self.cantidad
        super().save(*args, **kwargs)


class ReservaRestaurante(models.Model):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
        ('completada', 'Completada'),
    ]

    nombre_cliente = models.CharField(max_length=200, verbose_name='Nombre del cliente')
    telefono = models.CharField(max_length=20, verbose_name='Telefono')
    email = models.EmailField(blank=True, default='', verbose_name='Correo electronico')
    mesa = models.ForeignKey(
        Mesa, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Mesa'
    )
    fecha_hora = models.DateTimeField(verbose_name='Fecha y hora')
    numero_personas = models.PositiveIntegerField(verbose_name='Numero de personas')
    estado = models.CharField(
        max_length=12, choices=ESTADO_CHOICES, default='pendiente',
        verbose_name='Estado'
    )
    notas = models.TextField(blank=True, default='', verbose_name='Notas')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creacion')

    class Meta:
        verbose_name = 'Reserva'
        verbose_name_plural = 'Reservas'
        ordering = ['-fecha_hora']

    def __str__(self):
        return f"Reserva {self.nombre_cliente} - {self.fecha_hora.strftime('%d/%m/%Y %H:%M')}"
