from django.contrib import admin
from .models import (
    TipoEmpleado, Empleado, ConceptoNomina, PeriodoNomina, Nomina, DetalleNomina
)


@admin.register(TipoEmpleado)
class TipoEmpleadoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'aplica_seguridad_social', 'aplica_prestaciones']
    search_fields = ['nombre']


@admin.register(Empleado)
class EmpleadoAdmin(admin.ModelAdmin):
    list_display = [
        'numero_documento', 'nombres', 'apellidos', 'cargo',
        'tipo_contrato', 'salario_base', 'activo',
    ]
    list_filter = ['activo', 'tipo_contrato', 'tipo_empleado', 'tipo_documento']
    search_fields = ['nombres', 'apellidos', 'numero_documento', 'cargo']
    list_editable = ['activo']


@admin.register(ConceptoNomina)
class ConceptoNominaAdmin(admin.ModelAdmin):
    list_display = [
        'codigo', 'nombre', 'tipo', 'es_porcentaje',
        'valor_defecto', 'porcentaje_defecto', 'activo', 'obligatorio',
    ]
    list_filter = ['tipo', 'activo', 'obligatorio', 'es_porcentaje']
    search_fields = ['codigo', 'nombre']
    list_editable = ['activo', 'obligatorio']


@admin.register(PeriodoNomina)
class PeriodoNominaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo', 'fecha_inicio', 'fecha_fin', 'cerrado']
    list_filter = ['tipo', 'cerrado']
    list_editable = ['cerrado']


class DetalleNominaInline(admin.TabularInline):
    model = DetalleNomina
    extra = 0
    readonly_fields = ['concepto', 'cantidad', 'base', 'valor']


@admin.register(Nomina)
class NominaAdmin(admin.ModelAdmin):
    list_display = [
        'empleado', 'periodo', 'total_devengado', 'total_deducciones',
        'total_aportes', 'neto_pagar', 'estado',
    ]
    list_filter = ['estado', 'periodo']
    search_fields = ['empleado__nombres', 'empleado__apellidos', 'empleado__numero_documento']
    list_editable = ['estado']
    inlines = [DetalleNominaInline]


@admin.register(DetalleNomina)
class DetalleNominaAdmin(admin.ModelAdmin):
    list_display = ['nomina', 'concepto', 'cantidad', 'base', 'valor']
    list_filter = ['concepto__tipo', 'concepto']
    search_fields = ['nomina__empleado__nombres', 'nomina__empleado__apellidos']
