from django.core.management.base import BaseCommand
from core.models import ModuleRegistry
from pos.models import ModulePlan


MODULES = [
    {
        'code': 'pos', 'name': 'Punto de Venta',
        'description': 'Terminal de venta con gestion de sesiones de caja, puntos de venta multiples y facturacion rapida.',
        'icon': 'bi-cart3', 'category': 'ventas',
        'monthly_price': 49900, 'is_free': False, 'is_base': False, 'sort_order': 1,
    },
    {
        'code': 'inventory', 'name': 'Inventario',
        'description': 'Control de stock por bodega, movimientos de inventario, categorias, proveedores y alertas de stock bajo.',
        'icon': 'bi-boxes', 'category': 'inventario',
        'monthly_price': 39900, 'is_free': False, 'is_base': False, 'sort_order': 2,
    },
    {
        'code': 'invoicing', 'name': 'Facturacion Electronica',
        'description': 'Facturacion electronica DIAN via Factus, notas credito, descarga PDF/XML y envio por correo.',
        'icon': 'bi-file-earmark-text', 'category': 'ventas',
        'monthly_price': 0, 'is_free': True, 'is_base': True, 'sort_order': 3,
    },
    {
        'code': 'customer_tracking', 'name': 'CRM / Seguimiento Clientes',
        'description': 'Historial de interacciones, seguimientos, llamadas, correos y notas por cliente.',
        'icon': 'bi-person-lines-fill', 'category': 'ventas',
        'monthly_price': 29900, 'is_free': False, 'is_base': False, 'sort_order': 4,
    },
    {
        'code': 'reports', 'name': 'Reportes y Balance',
        'description': 'Mini balance, reportes de ventas por metodo de pago, gastos por categoria, top productos y clientes.',
        'icon': 'bi-graph-up', 'category': 'finanzas',
        'monthly_price': 29900, 'is_free': False, 'is_base': False, 'sort_order': 5,
    },
    {
        'code': 'expenses', 'name': 'Gestion de Gastos',
        'description': 'Registro y categorizacion de gastos, control de egresos por metodo de pago.',
        'icon': 'bi-cash-coin', 'category': 'finanzas',
        'monthly_price': 19900, 'is_free': False, 'is_base': False, 'sort_order': 6,
    },
    {
        'code': 'multi_pos', 'name': 'Multi Punto de Venta',
        'description': 'Gestion de multiples puntos de venta con bodegas asignadas y sesiones independientes.',
        'icon': 'bi-shop-window', 'category': 'ventas',
        'monthly_price': 69900, 'is_free': False, 'is_base': False, 'sort_order': 7,
    },
    {
        'code': 'accounting', 'name': 'Contabilidad',
        'description': 'Plan de cuentas PUC colombiano, asientos contables, libro diario, libro mayor, balance general y estado de resultados.',
        'icon': 'bi-journal-text', 'category': 'finanzas',
        'monthly_price': 79900, 'is_free': False, 'is_base': False, 'sort_order': 8,
    },
    {
        'code': 'hotel', 'name': 'Gestion Hotelera',
        'description': 'Tipos de habitacion, reservas, check-in/check-out, consumos de habitacion, pagos y facturacion integrada.',
        'icon': 'bi-building', 'category': 'operaciones',
        'monthly_price': 89900, 'is_free': False, 'is_base': False, 'sort_order': 9,
    },
    {
        'code': 'restaurant', 'name': 'Restaurante',
        'description': 'Mesas, menu por categorias, ordenes, vista de cocina, reservas y cierre de cuentas con factura.',
        'icon': 'bi-cup-hot', 'category': 'operaciones',
        'monthly_price': 69900, 'is_free': False, 'is_base': False, 'sort_order': 10,
    },
    {
        'code': 'parking', 'name': 'Parqueadero',
        'description': 'Espacios, tipos de vehiculo, tickets de entrada/salida, tarifas por hora/dia/mes y abonos mensuales.',
        'icon': 'bi-car-front', 'category': 'operaciones',
        'monthly_price': 49900, 'is_free': False, 'is_base': False, 'sort_order': 11,
    },
    {
        'code': 'hr', 'name': 'Recursos Humanos / Nomina',
        'description': 'Empleados, tipos de contrato, conceptos de nomina, generacion masiva, liquidacion y aportes patronales.',
        'icon': 'bi-people-fill', 'category': 'rrhh',
        'monthly_price': 89900, 'is_free': False, 'is_base': False, 'sort_order': 12,
    },
    {
        'code': 'purchases', 'name': 'Compras',
        'description': 'Ordenes de compra a proveedores, recepcion de mercancia, actualizacion automatica de inventario.',
        'icon': 'bi-bag-check', 'category': 'inventario',
        'monthly_price': 49900, 'is_free': False, 'is_base': False, 'sort_order': 13,
    },
]


class Command(BaseCommand):
    help = 'Carga los modulos del ERP en la tabla ModuleRegistry'

    def handle(self, *args, **options):
        reg_created = 0
        reg_updated = 0
        plan_created = 0
        plan_updated = 0

        for mod_data in MODULES:
            # ModuleRegistry (core)
            obj, created = ModuleRegistry.objects.update_or_create(
                code=mod_data['code'],
                defaults=mod_data
            )
            if created:
                reg_created += 1
            else:
                reg_updated += 1

            # ModulePlan (pos) - para el marketplace
            plan_defaults = {
                'name': mod_data['name'],
                'description': mod_data['description'],
                'monthly_price': mod_data['monthly_price'],
                'is_free': mod_data['is_free'],
                'icon': mod_data['icon'],
                'active': True,
            }
            plan_obj, plan_was_created = ModulePlan.objects.update_or_create(
                code=mod_data['code'],
                defaults=plan_defaults
            )
            if plan_was_created:
                plan_created += 1
            else:
                plan_updated += 1

        self.stdout.write(self.style.SUCCESS(
            f'ModuleRegistry: {reg_created} creados, {reg_updated} actualizados\n'
            f'ModulePlan: {plan_created} creados, {plan_updated} actualizados'
        ))
