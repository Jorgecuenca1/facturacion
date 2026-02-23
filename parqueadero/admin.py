from django.contrib import admin
from .models import (
    TipoVehiculo, Vehiculo, EspacioParqueadero, TicketParqueadero, AbonoMensual
)


@admin.register(TipoVehiculo)
class TipoVehiculoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tarifa_hora', 'tarifa_dia', 'tarifa_mes']
    search_fields = ['nombre']
    list_editable = ['tarifa_hora', 'tarifa_dia', 'tarifa_mes']


@admin.register(Vehiculo)
class VehiculoAdmin(admin.ModelAdmin):
    list_display = ['placa', 'tipo', 'marca', 'color', 'propietario', 'telefono']
    search_fields = ['placa', 'marca', 'color']
    list_filter = ['tipo']


@admin.register(EspacioParqueadero)
class EspacioParqueaderoAdmin(admin.ModelAdmin):
    list_display = ['numero', 'nivel', 'tipo_vehiculo', 'estado', 'activo']
    list_filter = ['estado', 'activo', 'tipo_vehiculo', 'nivel']
    list_editable = ['estado', 'activo']
    search_fields = ['numero']


@admin.register(TicketParqueadero)
class TicketParqueaderoAdmin(admin.ModelAdmin):
    list_display = ['numero_ticket', 'placa', 'tipo_vehiculo', 'espacio', 'entrada', 'salida', 'horas', 'valor', 'estado', 'created_by']
    list_filter = ['estado', 'tipo_vehiculo', 'entrada']
    search_fields = ['numero_ticket', 'placa']
    date_hierarchy = 'entrada'
    readonly_fields = ['numero_ticket', 'entrada']


@admin.register(AbonoMensual)
class AbonoMensualAdmin(admin.ModelAdmin):
    list_display = ['vehiculo', 'espacio', 'mes', 'valor', 'pagado', 'fecha_pago', 'created_at']
    list_filter = ['pagado', 'mes']
    list_editable = ['pagado']
    search_fields = ['vehiculo__placa']
    date_hierarchy = 'mes'
