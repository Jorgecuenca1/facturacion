from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal


class TipoEmpleado(models.Model):
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    aplica_seguridad_social = models.BooleanField(default=True, verbose_name='Aplica Seguridad Social')
    aplica_prestaciones = models.BooleanField(default=True, verbose_name='Aplica Prestaciones')

    class Meta:
        verbose_name = 'Tipo de Empleado'
        verbose_name_plural = 'Tipos de Empleado'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Empleado(models.Model):
    TIPO_DOCUMENTO_CHOICES = [
        ('CC', 'Cedula de Ciudadania'),
        ('TI', 'Tarjeta de Identidad'),
        ('CE', 'Cedula de Extranjeria'),
        ('PA', 'Pasaporte'),
    ]

    TIPO_CONTRATO_CHOICES = [
        ('indefinido', 'Termino Indefinido'),
        ('fijo', 'Termino Fijo'),
        ('obra_labor', 'Obra o Labor'),
        ('servicios', 'Prestacion de Servicios'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Usuario')
    tipo_empleado = models.ForeignKey(TipoEmpleado, on_delete=models.PROTECT, verbose_name='Tipo de Empleado')
    tipo_documento = models.CharField(max_length=5, choices=TIPO_DOCUMENTO_CHOICES, default='CC', verbose_name='Tipo de Documento')
    numero_documento = models.CharField(max_length=20, unique=True, verbose_name='Numero de Documento')
    nombres = models.CharField(max_length=100, verbose_name='Nombres')
    apellidos = models.CharField(max_length=100, verbose_name='Apellidos')
    email = models.EmailField(blank=True, default='', verbose_name='Correo Electronico')
    telefono = models.CharField(max_length=20, blank=True, default='', verbose_name='Telefono')
    direccion = models.CharField(max_length=300, blank=True, default='', verbose_name='Direccion')
    fecha_nacimiento = models.DateField(null=True, blank=True, verbose_name='Fecha de Nacimiento')
    fecha_ingreso = models.DateField(verbose_name='Fecha de Ingreso')
    fecha_retiro = models.DateField(null=True, blank=True, verbose_name='Fecha de Retiro')
    tipo_contrato = models.CharField(max_length=20, choices=TIPO_CONTRATO_CHOICES, default='indefinido', verbose_name='Tipo de Contrato')
    cargo = models.CharField(max_length=100, verbose_name='Cargo')
    departamento = models.CharField(max_length=100, blank=True, default='', verbose_name='Departamento')
    salario_base = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Salario Base')
    activo = models.BooleanField(default=True, verbose_name='Activo')

    class Meta:
        verbose_name = 'Empleado'
        verbose_name_plural = 'Empleados'
        ordering = ['apellidos', 'nombres']

    def __str__(self):
        return self.nombre_completo

    @property
    def nombre_completo(self):
        return f'{self.nombres} {self.apellidos}'


class ConceptoNomina(models.Model):
    TIPO_CHOICES = [
        ('devengado', 'Devengado'),
        ('deduccion', 'Deduccion'),
        ('aporte', 'Aporte Patronal'),
    ]

    codigo = models.CharField(max_length=10, unique=True, verbose_name='Codigo')
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES, default='devengado', verbose_name='Tipo')
    es_porcentaje = models.BooleanField(default=False, verbose_name='Es Porcentaje')
    valor_defecto = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Valor por Defecto')
    porcentaje_defecto = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='Porcentaje por Defecto')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    obligatorio = models.BooleanField(default=False, verbose_name='Obligatorio')

    class Meta:
        verbose_name = 'Concepto de Nomina'
        verbose_name_plural = 'Conceptos de Nomina'
        ordering = ['codigo']

    def __str__(self):
        return f'{self.codigo} - {self.nombre}'


class PeriodoNomina(models.Model):
    TIPO_CHOICES = [
        ('quincenal', 'Quincenal'),
        ('mensual', 'Mensual'),
    ]

    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES, default='mensual', verbose_name='Tipo')
    fecha_inicio = models.DateField(verbose_name='Fecha de Inicio')
    fecha_fin = models.DateField(verbose_name='Fecha de Fin')
    cerrado = models.BooleanField(default=False, verbose_name='Cerrado')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creacion')

    class Meta:
        verbose_name = 'Periodo de Nomina'
        verbose_name_plural = 'Periodos de Nomina'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return self.nombre


class Nomina(models.Model):
    ESTADO_CHOICES = [
        ('borrador', 'Borrador'),
        ('calculada', 'Calculada'),
        ('aprobada', 'Aprobada'),
        ('pagada', 'Pagada'),
    ]

    periodo = models.ForeignKey(PeriodoNomina, on_delete=models.PROTECT, verbose_name='Periodo')
    empleado = models.ForeignKey(Empleado, on_delete=models.PROTECT, verbose_name='Empleado')
    total_devengado = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Total Devengado')
    total_deducciones = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Total Deducciones')
    total_aportes = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Total Aportes Patronales')
    neto_pagar = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Neto a Pagar')
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='borrador', verbose_name='Estado')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creacion')

    class Meta:
        verbose_name = 'Nomina'
        verbose_name_plural = 'Nominas'
        ordering = ['-created_at']
        unique_together = ['periodo', 'empleado']

    def __str__(self):
        return f'Nomina {self.empleado.nombre_completo} - {self.periodo.nombre}'

    def calcular_totales(self):
        detalles = self.detalles.all()
        self.total_devengado = sum(
            d.valor for d in detalles if d.concepto.tipo == 'devengado'
        ) or Decimal('0')
        self.total_deducciones = sum(
            d.valor for d in detalles if d.concepto.tipo == 'deduccion'
        ) or Decimal('0')
        self.total_aportes = sum(
            d.valor for d in detalles if d.concepto.tipo == 'aporte'
        ) or Decimal('0')
        self.neto_pagar = self.total_devengado - self.total_deducciones
        self.estado = 'calculada'
        self.save()


class DetalleNomina(models.Model):
    nomina = models.ForeignKey(Nomina, on_delete=models.CASCADE, related_name='detalles', verbose_name='Nomina')
    concepto = models.ForeignKey(ConceptoNomina, on_delete=models.PROTECT, verbose_name='Concepto')
    cantidad = models.DecimalField(max_digits=10, decimal_places=2, default=1, verbose_name='Cantidad')
    base = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Base')
    valor = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Valor')

    class Meta:
        verbose_name = 'Detalle de Nomina'
        verbose_name_plural = 'Detalles de Nomina'
        ordering = ['concepto__tipo', 'concepto__codigo']

    def __str__(self):
        return f'{self.concepto.nombre}: ${self.valor}'
