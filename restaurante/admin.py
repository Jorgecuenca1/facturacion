from django.contrib import admin
from .models import (
    Mesa, CategoriaMenu, ItemMenu, Orden, DetalleOrden, ReservaRestaurante
)


@admin.register(Mesa)
class MesaAdmin(admin.ModelAdmin):
    list_display = ['numero', 'capacidad', 'ubicacion', 'estado', 'activa']
    list_filter = ['estado', 'activa', 'ubicacion']
    list_editable = ['estado', 'activa']
    search_fields = ['numero']


@admin.register(CategoriaMenu)
class CategoriaMenuAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'orden', 'activa']
    list_filter = ['activa']
    list_editable = ['orden', 'activa']
    search_fields = ['nombre']


@admin.register(ItemMenu)
class ItemMenuAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'categoria', 'precio', 'disponible', 'tiempo_preparacion']
    list_filter = ['categoria', 'disponible']
    list_editable = ['precio', 'disponible']
    search_fields = ['nombre']


class DetalleOrdenInline(admin.TabularInline):
    model = DetalleOrden
    extra = 0
    readonly_fields = ['subtotal']


@admin.register(Orden)
class OrdenAdmin(admin.ModelAdmin):
    list_display = ['numero_orden', 'mesa', 'mesero', 'estado', 'total', 'created_at']
    list_filter = ['estado', 'mesero', 'created_at']
    search_fields = ['numero_orden']
    inlines = [DetalleOrdenInline]
    date_hierarchy = 'created_at'


@admin.register(DetalleOrden)
class DetalleOrdenAdmin(admin.ModelAdmin):
    list_display = ['orden', 'item_menu', 'cantidad', 'precio_unitario', 'subtotal', 'estado']
    list_filter = ['estado']


@admin.register(ReservaRestaurante)
class ReservaRestauranteAdmin(admin.ModelAdmin):
    list_display = ['nombre_cliente', 'telefono', 'mesa', 'fecha_hora', 'numero_personas', 'estado']
    list_filter = ['estado', 'fecha_hora']
    search_fields = ['nombre_cliente', 'telefono']
    date_hierarchy = 'fecha_hora'
