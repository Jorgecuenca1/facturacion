from django.contrib import admin
from .models import (
    TipoCuenta, CuentaContable, TipoDiario,
    AsientoContable, LineaAsiento
)


@admin.register(TipoCuenta)
class TipoCuentaAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'tipo', 'naturaleza']
    search_fields = ['codigo', 'nombre']
    list_filter = ['tipo', 'naturaleza']


@admin.register(CuentaContable)
class CuentaContableAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'tipo_cuenta', 'nivel', 'es_detalle', 'activa']
    search_fields = ['codigo', 'nombre']
    list_filter = ['tipo_cuenta', 'nivel', 'es_detalle', 'activa']
    raw_id_fields = ['padre']


@admin.register(TipoDiario)
class TipoDiarioAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'prefijo_secuencia', 'siguiente_numero']
    search_fields = ['codigo', 'nombre']


class LineaAsientoInline(admin.TabularInline):
    model = LineaAsiento
    extra = 1
    raw_id_fields = ['cuenta']


@admin.register(AsientoContable)
class AsientoContableAdmin(admin.ModelAdmin):
    list_display = ['numero', 'fecha', 'tipo_diario', 'descripcion', 'total_debito', 'total_credito', 'esta_balanceado', 'estado']
    search_fields = ['numero', 'descripcion', 'referencia']
    list_filter = ['estado', 'tipo_diario', 'esta_balanceado', 'fecha']
    date_hierarchy = 'fecha'
    inlines = [LineaAsientoInline]
    readonly_fields = ['total_debito', 'total_credito', 'esta_balanceado']


@admin.register(LineaAsiento)
class LineaAsientoAdmin(admin.ModelAdmin):
    list_display = ['asiento', 'cuenta', 'descripcion', 'debito', 'credito', 'tercero']
    search_fields = ['cuenta__codigo', 'cuenta__nombre', 'descripcion', 'tercero']
    list_filter = ['asiento__estado']
    raw_id_fields = ['asiento', 'cuenta']
