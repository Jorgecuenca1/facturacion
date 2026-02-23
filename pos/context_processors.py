def module_access(request):
    """Agrega informacion de acceso a modulos al contexto de los templates."""
    MODULE_FIELDS = [
        'has_pos', 'has_inventory', 'has_invoicing', 'has_customer_tracking',
        'has_reports', 'has_expenses', 'has_multi_pos', 'has_accounting',
        'has_hotel', 'has_restaurant', 'has_parking', 'has_hr', 'has_purchases',
    ]
    all_false = {k: False for k in MODULE_FIELDS}
    all_false['business_profile'] = None
    all_false['is_company_owner'] = False
    all_false['is_company_employee'] = False
    all_false['user_role'] = None

    if not request.user.is_authenticated:
        return all_false

    # Super Admin (duenos de ProPOS) → acceso total
    if request.user.is_superuser:
        result = {k: True for k in MODULE_FIELDS}
        result['business_profile'] = getattr(request.user, 'business_profile', None)
        result['is_company_owner'] = False
        result['is_company_employee'] = False
        result['user_role'] = 'superadmin'
        return result

    # Dueno de empresa → acceso segun modulos comprados
    profile = getattr(request.user, 'business_profile', None)
    if profile:
        result = {k: getattr(profile, k) for k in MODULE_FIELDS}
        result['business_profile'] = profile
        result['is_company_owner'] = True
        result['is_company_employee'] = False
        result['user_role'] = 'owner'
        return result

    # Empleado de empresa → interseccion: empresa tiene modulo AND usuario tiene permiso
    company_user = getattr(request.user, 'company_user', None)
    if company_user and company_user.is_active:
        company = company_user.company
        # Mapeo has_X → can_X
        CAN_FIELDS = {
            'has_pos': 'can_pos',
            'has_inventory': 'can_inventory',
            'has_invoicing': 'can_invoicing',
            'has_customer_tracking': 'can_customer_tracking',
            'has_reports': 'can_reports',
            'has_expenses': 'can_expenses',
            'has_multi_pos': 'can_multi_pos',
            'has_accounting': 'can_accounting',
            'has_hotel': 'can_hotel',
            'has_restaurant': 'can_restaurant',
            'has_parking': 'can_parking',
            'has_hr': 'can_hr',
            'has_purchases': 'can_purchases',
        }
        result = {}
        for has_field, can_field in CAN_FIELDS.items():
            result[has_field] = getattr(company, has_field) and getattr(company_user, can_field)
        result['business_profile'] = company
        result['is_company_owner'] = False
        result['is_company_employee'] = True
        result['user_role'] = company_user.role
        return result

    return all_false
