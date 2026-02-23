from decimal import Decimal
from django.utils import timezone
from .models import (
    TipoCuenta, CuentaContable, TipoDiario,
    AsientoContable, LineaAsiento
)


def _get_or_create_tipo_cuenta(codigo, nombre, tipo, naturaleza):
    """Obtiene o crea un tipo de cuenta."""
    obj, created = TipoCuenta.objects.get_or_create(
        codigo=codigo,
        defaults={
            'nombre': nombre,
            'tipo': tipo,
            'naturaleza': naturaleza,
        }
    )
    return obj


def _get_or_create_cuenta(codigo, nombre, tipo_cuenta_codigo, tipo_cuenta_nombre, tipo, naturaleza):
    """Obtiene o crea una cuenta contable."""
    try:
        return CuentaContable.objects.get(codigo=codigo)
    except CuentaContable.DoesNotExist:
        tipo_cuenta = _get_or_create_tipo_cuenta(
            tipo_cuenta_codigo, tipo_cuenta_nombre, tipo, naturaleza
        )
        # Determinar nivel y padre
        nivel = 4
        code_len = len(codigo)
        if code_len <= 1:
            nivel = 1
        elif code_len <= 2:
            nivel = 2
        elif code_len <= 4:
            nivel = 3
        else:
            nivel = 4

        padre = None
        if code_len > 2:
            possible_parents = [codigo[:-2], codigo[:-1]]
            for p_code in possible_parents:
                try:
                    padre = CuentaContable.objects.get(codigo=p_code)
                    break
                except CuentaContable.DoesNotExist:
                    continue

        return CuentaContable.objects.create(
            codigo=codigo,
            nombre=nombre,
            tipo_cuenta=tipo_cuenta,
            padre=padre,
            nivel=nivel,
            es_detalle=True,
            activa=True,
        )


def _get_or_create_tipo_diario(codigo, nombre, prefijo=''):
    """Obtiene o crea un tipo de diario."""
    obj, created = TipoDiario.objects.get_or_create(
        codigo=codigo,
        defaults={
            'nombre': nombre,
            'prefijo_secuencia': prefijo or codigo,
            'siguiente_numero': 1,
        }
    )
    return obj


def create_invoice_journal_entry(invoice, user):
    """
    Crea un asiento contable para una factura de venta.
    Debito: 130505 Clientes nacionales = total
    Credito: 413505 Venta de mercancias = subtotal
    Credito: 240805 IVA por pagar = tax_total
    """
    # Obtener o crear cuentas necesarias
    cuenta_clientes = _get_or_create_cuenta(
        '130505', 'Clientes nacionales', '1', 'Activo', 'activo', 'debito'
    )
    cuenta_ventas = _get_or_create_cuenta(
        '413505', 'Venta de mercancias', '4', 'Ingresos', 'ingreso', 'credito'
    )
    cuenta_iva = _get_or_create_cuenta(
        '240805', 'IVA por pagar', '2', 'Pasivo', 'pasivo', 'credito'
    )

    # Obtener o crear tipo de diario
    tipo_diario = _get_or_create_tipo_diario('VT', 'Ventas', 'VT')
    numero = tipo_diario.obtener_siguiente_numero()

    total = Decimal(str(invoice.total))
    subtotal = Decimal(str(invoice.subtotal))
    tax_total = Decimal(str(invoice.tax_total))

    # Crear asiento
    asiento = AsientoContable.objects.create(
        numero=numero,
        tipo_diario=tipo_diario,
        fecha=timezone.now().date(),
        descripcion=f'Factura de venta: {invoice.factus_number or invoice.reference_code}',
        estado='contabilizado',
        origen_tipo='invoice',
        origen_id=invoice.pk,
        referencia=invoice.factus_number or invoice.reference_code,
        created_by=user,
    )

    # Linea debito: Clientes
    LineaAsiento.objects.create(
        asiento=asiento,
        cuenta=cuenta_clientes,
        descripcion=f'Factura {invoice.factus_number or invoice.reference_code}',
        debito=total,
        credito=Decimal('0.00'),
        tercero=str(invoice.customer) if invoice.customer else '',
        numero_linea=1,
    )

    # Linea credito: Ventas
    LineaAsiento.objects.create(
        asiento=asiento,
        cuenta=cuenta_ventas,
        descripcion=f'Venta de mercancias',
        debito=Decimal('0.00'),
        credito=subtotal,
        tercero=str(invoice.customer) if invoice.customer else '',
        numero_linea=2,
    )

    # Linea credito: IVA (si aplica)
    if tax_total > 0:
        LineaAsiento.objects.create(
            asiento=asiento,
            cuenta=cuenta_iva,
            descripcion=f'IVA factura {invoice.factus_number or invoice.reference_code}',
            debito=Decimal('0.00'),
            credito=tax_total,
            tercero='',
            numero_linea=3,
        )

    asiento.calcular_totales()
    return asiento


def create_expense_journal_entry(expense, user):
    """
    Crea un asiento contable para un gasto.
    Debito: 5195XX Gastos diversos = amount
    Credito: 110505 Caja general = amount
    """
    # Obtener o crear cuentas necesarias
    cuenta_gastos = _get_or_create_cuenta(
        '519505', 'Elementos de aseo y cafeteria', '5', 'Gastos', 'gasto', 'debito'
    )

    # Si la categoria del gasto tiene un mapeo, usar esa cuenta
    if hasattr(expense, 'category') and expense.category:
        cat_name = expense.category.name.lower()
        gastos_map = {
            'servicios': ('513505', 'Aseo y vigilancia'),
            'aseo': ('513505', 'Aseo y vigilancia'),
            'energia': ('513515', 'Energia electrica'),
            'agua': ('513510', 'Acueducto y alcantarillado'),
            'telefono': ('513520', 'Telefono'),
            'arriendo': ('512005', 'Arrendamientos'),
            'papeleria': ('519510', 'Utiles papeleria y fotocopias'),
            'mantenimiento': ('514505', 'Mantenimiento'),
        }
        for key, (cod, nom) in gastos_map.items():
            if key in cat_name:
                cuenta_gastos = _get_or_create_cuenta(
                    cod, nom, '5', 'Gastos', 'gasto', 'debito'
                )
                break

    cuenta_caja = _get_or_create_cuenta(
        '110505', 'Caja general', '1', 'Activo', 'activo', 'debito'
    )

    # Obtener o crear tipo de diario
    tipo_diario = _get_or_create_tipo_diario('CG', 'General', 'CG')
    numero = tipo_diario.obtener_siguiente_numero()

    amount = Decimal(str(expense.amount))

    # Crear asiento
    asiento = AsientoContable.objects.create(
        numero=numero,
        tipo_diario=tipo_diario,
        fecha=expense.date,
        descripcion=f'Gasto: {expense.description}',
        estado='contabilizado',
        origen_tipo='expense',
        origen_id=expense.pk,
        referencia=expense.reference or '',
        created_by=user,
    )

    # Linea debito: Gasto
    LineaAsiento.objects.create(
        asiento=asiento,
        cuenta=cuenta_gastos,
        descripcion=expense.description,
        debito=amount,
        credito=Decimal('0.00'),
        tercero='',
        numero_linea=1,
    )

    # Linea credito: Caja
    LineaAsiento.objects.create(
        asiento=asiento,
        cuenta=cuenta_caja,
        descripcion=f'Pago gasto: {expense.description}',
        debito=Decimal('0.00'),
        credito=amount,
        tercero='',
        numero_linea=2,
    )

    asiento.calcular_totales()
    return asiento
