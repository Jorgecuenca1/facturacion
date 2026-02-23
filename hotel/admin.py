from django.contrib import admin
from .models import (
    TipoHabitacion, Habitacion, Huesped, Reserva,
    Hospedaje, ConsumoHabitacion, PagoHotel
)


@admin.register(TipoHabitacion)
class TipoHabitacionAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'precio_por_noche', 'capacidad_personas']
    search_fields = ['nombre']


@admin.register(Habitacion)
class HabitacionAdmin(admin.ModelAdmin):
    list_display = ['numero', 'tipo', 'piso', 'estado', 'activa']
    list_filter = ['estado', 'activa', 'tipo', 'piso']
    search_fields = ['numero']
    list_editable = ['estado', 'activa']


@admin.register(Huesped)
class HuespedAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo_documento', 'documento', 'telefono', 'email']
    search_fields = ['nombre', 'documento', 'email']
    list_filter = ['tipo_documento']


class ConsumoInline(admin.TabularInline):
    model = ConsumoHabitacion
    extra = 0
    readonly_fields = ['fecha']


class PagoInline(admin.TabularInline):
    model = PagoHotel
    extra = 0
    readonly_fields = ['fecha']


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = [
        'numero_reserva', 'huesped', 'habitacion', 'fecha_entrada',
        'fecha_salida', 'estado', 'precio_total', 'created_at'
    ]
    list_filter = ['estado', 'fecha_entrada']
    search_fields = ['numero_reserva', 'huesped__nombre']
    date_hierarchy = 'created_at'
    readonly_fields = ['numero_reserva', 'created_at']


@admin.register(Hospedaje)
class HospedajeAdmin(admin.ModelAdmin):
    list_display = [
        'numero_hospedaje', 'huesped', 'habitacion', 'fecha_checkin',
        'fecha_checkout', 'estado', 'precio_total'
    ]
    list_filter = ['estado', 'fecha_checkin']
    search_fields = ['numero_hospedaje', 'huesped__nombre']
    date_hierarchy = 'created_at'
    readonly_fields = ['numero_hospedaje', 'created_at']
    inlines = [ConsumoInline, PagoInline]


@admin.register(ConsumoHabitacion)
class ConsumoHabitacionAdmin(admin.ModelAdmin):
    list_display = ['hospedaje', 'producto', 'cantidad', 'precio_unitario', 'subtotal', 'fecha']
    list_filter = ['fecha']
    search_fields = ['hospedaje__numero_hospedaje', 'producto__name']
    date_hierarchy = 'fecha'


@admin.register(PagoHotel)
class PagoHotelAdmin(admin.ModelAdmin):
    list_display = ['hospedaje', 'monto', 'metodo_pago', 'referencia', 'fecha']
    list_filter = ['metodo_pago', 'fecha']
    search_fields = ['hospedaje__numero_hospedaje', 'referencia']
    date_hierarchy = 'fecha'
