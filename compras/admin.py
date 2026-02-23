from django.contrib import admin
from .models import OrdenCompra, DetalleOrdenCompra, RecepcionCompra, DetalleRecepcion


class DetalleOrdenCompraInline(admin.TabularInline):
    model = DetalleOrdenCompra
    extra = 0
    readonly_fields = ['subtotal']


class DetalleRecepcionInline(admin.TabularInline):
    model = DetalleRecepcion
    extra = 0


@admin.register(OrdenCompra)
class OrdenCompraAdmin(admin.ModelAdmin):
    list_display = ['numero', 'proveedor', 'fecha', 'estado', 'subtotal', 'impuestos', 'total', 'created_by', 'created_at']
    list_filter = ['estado', 'fecha', 'proveedor']
    search_fields = ['numero', 'proveedor__name']
    date_hierarchy = 'fecha'
    inlines = [DetalleOrdenCompraInline]
    readonly_fields = ['numero', 'subtotal', 'impuestos', 'total', 'created_by', 'created_at']


@admin.register(RecepcionCompra)
class RecepcionCompraAdmin(admin.ModelAdmin):
    list_display = ['id', 'orden', 'fecha', 'bodega', 'created_by', 'created_at']
    list_filter = ['fecha', 'bodega']
    search_fields = ['orden__numero']
    date_hierarchy = 'fecha'
    inlines = [DetalleRecepcionInline]
    readonly_fields = ['created_by', 'created_at']
