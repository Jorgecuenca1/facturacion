from functools import wraps
from django.shortcuts import render


MODULE_NAMES = {
    'pos': 'Punto de Venta',
    'inventory': 'Inventario',
    'invoicing': 'Facturacion',
    'customer_tracking': 'Seguimiento de Clientes',
    'reports': 'Reportes y Balance',
    'expenses': 'Gestion de Gastos',
    'multi_pos': 'Multi Punto de Venta',
    'accounting': 'Contabilidad',
    'hotel': 'Gestion Hotelera',
    'restaurant': 'Restaurante',
    'parking': 'Parqueadero',
    'hr': 'Recursos Humanos / Nomina',
    'purchases': 'Compras',
}

# Mapeo: codigo de modulo → campo has_ en BusinessProfile
MODULE_PROFILE_MAP = {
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

# Mapeo: codigo de modulo → campo can_ en CompanyUser
MODULE_USER_MAP = {
    'pos': 'can_pos',
    'inventory': 'can_inventory',
    'invoicing': 'can_invoicing',
    'customer_tracking': 'can_customer_tracking',
    'reports': 'can_reports',
    'expenses': 'can_expenses',
    'multi_pos': 'can_multi_pos',
    'accounting': 'can_accounting',
    'hotel': 'can_hotel',
    'restaurant': 'can_restaurant',
    'parking': 'can_parking',
    'hr': 'can_hr',
    'purchases': 'can_purchases',
}


def module_required(module_code):
    """Decorator que verifica si el usuario tiene acceso a un modulo."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                from django.shortcuts import redirect
                return redirect('login')

            # Super Admin (ProPOS) → acceso total
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            # Dueno de empresa → verificar modulos comprados
            profile = getattr(request.user, 'business_profile', None)
            if profile:
                field = MODULE_PROFILE_MAP.get(module_code)
                if field and getattr(profile, field, False):
                    return view_func(request, *args, **kwargs)
                return _render_no_access(request, module_code,
                    f'No tienes acceso al modulo "{MODULE_NAMES.get(module_code, module_code)}". Debes adquirir una suscripcion para activarlo.')

            # Empleado de empresa → interseccion
            company_user = getattr(request.user, 'company_user', None)
            if company_user and company_user.is_active:
                company = company_user.company
                has_field = MODULE_PROFILE_MAP.get(module_code)
                can_field = MODULE_USER_MAP.get(module_code)
                if has_field and can_field:
                    company_has = getattr(company, has_field, False)
                    user_can = getattr(company_user, can_field, False)
                    if company_has and user_can:
                        return view_func(request, *args, **kwargs)
                return _render_no_access(request, module_code,
                    f'No tienes permiso para acceder al modulo "{MODULE_NAMES.get(module_code, module_code)}". Contacta al administrador de tu empresa.')

            # Sin perfil ni empresa
            return render(request, 'pos/module_required.html', {
                'module_name': module_code,
                'message': 'Necesitas configurar tu perfil de negocio primero.'
            })

        return wrapper
    return decorator


def _render_no_access(request, module_code, message):
    return render(request, 'pos/module_required.html', {
        'module_name': MODULE_NAMES.get(module_code, module_code),
        'module_code': module_code,
        'message': message,
    })


def company_owner_required(view_func):
    """Decorator que permite acceso solo a duenos de empresa o superadmin."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.shortcuts import redirect
            return redirect('login')
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        profile = getattr(request.user, 'business_profile', None)
        if profile:
            return view_func(request, *args, **kwargs)
        return render(request, 'pos/module_required.html', {
            'module_name': 'Gestion de Usuarios',
            'message': 'Solo el administrador de la empresa puede gestionar usuarios.',
        })
    return wrapper
