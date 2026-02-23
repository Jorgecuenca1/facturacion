from django.db import models


class ModuleRegistry(models.Model):
    """Registro central de todos los modulos del ERP."""
    CATEGORY_CHOICES = [
        ('ventas', 'Ventas'),
        ('inventario', 'Inventario'),
        ('finanzas', 'Finanzas'),
        ('operaciones', 'Operaciones'),
        ('rrhh', 'Recursos Humanos'),
    ]

    code = models.CharField(max_length=30, unique=True, verbose_name='Codigo')
    name = models.CharField(max_length=100, verbose_name='Nombre')
    description = models.TextField(blank=True, default='', verbose_name='Descripcion')
    icon = models.CharField(max_length=50, default='bi-box', verbose_name='Icono Bootstrap')
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='ventas', verbose_name='Categoria')
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Precio mensual')
    annual_price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Precio anual')
    is_free = models.BooleanField(default=False, verbose_name='Gratuito')
    is_base = models.BooleanField(default=False, verbose_name='Modulo base')
    sort_order = models.IntegerField(default=0, verbose_name='Orden')
    active = models.BooleanField(default=True, verbose_name='Activo')

    class Meta:
        verbose_name = 'Modulo del Sistema'
        verbose_name_plural = 'Modulos del Sistema'
        ordering = ['sort_order', 'name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class CompanyModule(models.Model):
    """Modulos activados por empresa/usuario."""
    STATUS_CHOICES = [
        ('active', 'Activo'),
        ('trial', 'Prueba'),
        ('expired', 'Expirado'),
        ('suspended', 'Suspendido'),
    ]

    business_profile = models.ForeignKey(
        'pos.BusinessProfile', on_delete=models.CASCADE, related_name='company_modules'
    )
    module = models.ForeignKey(ModuleRegistry, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    activated_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = 'Modulo Activado'
        verbose_name_plural = 'Modulos Activados'
        unique_together = ['business_profile', 'module']

    def __str__(self):
        return f"{self.business_profile.business_name} - {self.module.name}"
