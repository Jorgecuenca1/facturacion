from django.contrib import admin
from .models import (
    Customer, Product, Invoice, InvoiceItem, CreditNote,
    Category, Supplier, Warehouse, ProductStock, StockMovement,
    BusinessProfile, POSStation, POSSession, ModulePlan,
    Subscription, CustomerInteraction, ExpenseCategory, Expense,
    CompanyUser
)


# === PERFIL DE NEGOCIO ===

@admin.register(BusinessProfile)
class BusinessProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'business_name', 'business_type', 'has_pos', 'has_inventory', 'has_invoicing', 'has_accounting', 'has_hotel', 'has_restaurant', 'has_parking', 'has_hr', 'has_purchases']
    list_filter = ['business_type', 'has_pos', 'has_inventory', 'has_invoicing', 'has_accounting', 'has_hotel', 'has_restaurant']
    list_editable = ['has_pos', 'has_inventory', 'has_invoicing', 'has_accounting', 'has_hotel', 'has_restaurant', 'has_parking', 'has_hr', 'has_purchases']
    search_fields = ['user__username', 'business_name', 'nit']
    fieldsets = (
        ('Usuario', {'fields': ('user',)}),
        ('Informacion del Negocio', {'fields': ('business_name', 'business_type', 'nit', 'address', 'phone', 'email')}),
        ('Modulos Ventas & POS', {
            'fields': ('has_pos', 'has_invoicing', 'has_customer_tracking', 'has_multi_pos'),
        }),
        ('Modulos Inventario & Compras', {
            'fields': ('has_inventory', 'has_purchases'),
        }),
        ('Modulos Finanzas', {
            'fields': ('has_accounting', 'has_reports', 'has_expenses'),
        }),
        ('Modulos Operaciones', {
            'fields': ('has_hotel', 'has_restaurant', 'has_parking'),
        }),
        ('Modulo RRHH', {
            'fields': ('has_hr',),
        }),
    )


# === CATEGORIAS ===

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'active']
    search_fields = ['name']
    list_filter = ['active']


# === PROVEEDORES ===

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_name', 'phone', 'email', 'nit', 'active']
    search_fields = ['name', 'nit', 'contact_name']
    list_filter = ['active']


# === CLIENTES ===

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['identification', 'names', 'email', 'phone', 'legal_organization_id']
    search_fields = ['identification', 'names', 'email']


# === PRODUCTOS ===

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['code_reference', 'name', 'price', 'cost_price', 'stock_quantity', 'min_stock', 'category', 'tax_rate', 'active']
    search_fields = ['code_reference', 'name', 'barcode']
    list_filter = ['active', 'tax_rate', 'category', 'supplier']
    list_editable = ['stock_quantity', 'min_stock']


# === BODEGAS ===

@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'is_default', 'active']
    list_filter = ['active', 'is_default']


# === STOCK POR BODEGA ===

@admin.register(ProductStock)
class ProductStockAdmin(admin.ModelAdmin):
    list_display = ['product', 'warehouse', 'quantity', 'min_stock']
    list_filter = ['warehouse']
    search_fields = ['product__name']
    list_editable = ['quantity', 'min_stock']


# === MOVIMIENTOS DE INVENTARIO ===

@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ['product', 'warehouse', 'movement_type', 'quantity', 'unit_cost', 'reference', 'created_by', 'created_at']
    list_filter = ['movement_type', 'warehouse', 'created_at']
    search_fields = ['product__name', 'reference']
    date_hierarchy = 'created_at'


# === FACTURAS ===

class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 0


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['reference_code', 'factus_number', 'customer', 'total', 'status', 'pos_station', 'created_at']
    search_fields = ['reference_code', 'factus_number', 'customer__names']
    list_filter = ['status', 'payment_form', 'pos_station']
    inlines = [InvoiceItemInline]
    date_hierarchy = 'created_at'


# === NOTAS CREDITO ===

@admin.register(CreditNote)
class CreditNoteAdmin(admin.ModelAdmin):
    list_display = ['reference_code', 'factus_number', 'invoice', 'total', 'status', 'created_at']
    search_fields = ['reference_code', 'factus_number']
    list_filter = ['status']


# === PUNTOS DE VENTA ===

@admin.register(POSStation)
class POSStationAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'warehouse', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code']


# === SESIONES DE CAJA ===

@admin.register(POSSession)
class POSSessionAdmin(admin.ModelAdmin):
    list_display = ['station', 'user', 'opening_amount', 'total_sales', 'closing_amount', 'difference', 'status', 'opened_at', 'closed_at']
    list_filter = ['status', 'station', 'user']
    date_hierarchy = 'opened_at'


# === PLANES Y SUSCRIPCIONES ===

@admin.register(ModulePlan)
class ModulePlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'monthly_price', 'is_free', 'active']
    list_filter = ['active', 'is_free']
    list_editable = ['monthly_price', 'is_free', 'active']


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'module', 'start_date', 'end_date', 'status', 'amount_paid', 'payment_method']
    list_filter = ['status', 'module']
    list_editable = ['status']
    search_fields = ['user__username', 'payment_reference']
    date_hierarchy = 'created_at'

    actions = ['activate_subscription']

    @admin.action(description='Activar suscripciones seleccionadas y modulos')
    def activate_subscription(self, request, queryset):
        for sub in queryset:
            sub.status = 'active'
            sub.save()
            # Activar modulo en el perfil del usuario
            profile, _ = BusinessProfile.objects.get_or_create(
                user=sub.user, defaults={'business_name': sub.user.username}
            )
            module_map = {
                'pos': 'has_pos',
                'inventory': 'has_inventory',
                'invoicing': 'has_invoicing',
                'customer_tracking': 'has_customer_tracking',
                'reports': 'has_reports',
                'expenses': 'has_expenses',
                'multi_pos': 'has_multi_pos',
                'accounting': 'has_accounting',
                'hotel': 'has_hotel',
                'restaurant': 'has_restaurant',
                'parking': 'has_parking',
                'hr': 'has_hr',
                'purchases': 'has_purchases',
            }
            field = module_map.get(sub.module.code)
            if field:
                setattr(profile, field, True)
                profile.save()
        self.message_user(request, f'{queryset.count()} suscripciones activadas y modulos habilitados.')


# === SEGUIMIENTO DE CLIENTES ===

@admin.register(CustomerInteraction)
class CustomerInteractionAdmin(admin.ModelAdmin):
    list_display = ['customer', 'interaction_type', 'subject', 'next_followup', 'created_by', 'created_at']
    list_filter = ['interaction_type', 'created_at']
    search_fields = ['customer__names', 'subject']
    date_hierarchy = 'created_at'


# === GASTOS ===

@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['description', 'category', 'amount', 'date', 'payment_method', 'created_by']
    list_filter = ['category', 'payment_method', 'date']
    search_fields = ['description', 'reference']
    date_hierarchy = 'date'


@admin.register(CompanyUser)
class CompanyUserAdmin(admin.ModelAdmin):
    list_display = ['user', 'company', 'role', 'is_active', 'can_pos', 'can_invoicing', 'can_inventory', 'can_accounting', 'created_at']
    list_filter = ['role', 'is_active', 'company']
    search_fields = ['user__username', 'company__business_name']
    list_editable = ['role', 'is_active']
