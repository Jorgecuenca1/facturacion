import json
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q, Count
from pos.decorators import module_required
from .models import (
    CuentaContable, TipoCuenta, TipoDiario,
    AsientoContable, LineaAsiento
)
from .forms import CuentaContableForm, AsientoContableForm


# === DASHBOARD ===

@login_required
@module_required('accounting')
def dashboard(request):
    total_cuentas = CuentaContable.objects.filter(activa=True).count()
    total_asientos = AsientoContable.objects.count()
    asientos_sin_balancear = AsientoContable.objects.filter(
        esta_balanceado=False, estado='borrador'
    ).count()
    recent_entries = AsientoContable.objects.all()[:10]

    context = {
        'total_cuentas': total_cuentas,
        'total_asientos': total_asientos,
        'asientos_sin_balancear': asientos_sin_balancear,
        'recent_entries': recent_entries,
    }
    return render(request, 'contabilidad/dashboard.html', context)


# === PLAN DE CUENTAS ===

@login_required
@module_required('accounting')
def plan_cuentas_list(request):
    search = request.GET.get('search', '')
    cuentas = CuentaContable.objects.select_related('tipo_cuenta', 'padre').all()
    if search:
        cuentas = cuentas.filter(
            Q(codigo__icontains=search) | Q(nombre__icontains=search)
        )
    context = {
        'cuentas': cuentas,
        'search': search,
    }
    return render(request, 'contabilidad/plan_cuentas_list.html', context)


@login_required
@module_required('accounting')
def plan_cuentas_create(request):
    if request.method == 'POST':
        form = CuentaContableForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cuenta creada exitosamente.')
            return redirect('contabilidad:plan_cuentas_list')
    else:
        form = CuentaContableForm()
    context = {
        'form': form,
        'title': 'Nueva Cuenta Contable',
    }
    return render(request, 'contabilidad/plan_cuentas_form.html', context)


@login_required
@module_required('accounting')
def plan_cuentas_edit(request, pk):
    cuenta = get_object_or_404(CuentaContable, pk=pk)
    if request.method == 'POST':
        form = CuentaContableForm(request.POST, instance=cuenta)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cuenta actualizada exitosamente.')
            return redirect('contabilidad:plan_cuentas_list')
    else:
        form = CuentaContableForm(instance=cuenta)
    context = {
        'form': form,
        'title': f'Editar Cuenta: {cuenta.codigo}',
        'cuenta': cuenta,
    }
    return render(request, 'contabilidad/plan_cuentas_form.html', context)


# === ASIENTOS CONTABLES ===

@login_required
@module_required('accounting')
def asiento_list(request):
    asientos = AsientoContable.objects.select_related('tipo_diario', 'created_by').all()

    estado = request.GET.get('estado', '')
    fecha_desde = request.GET.get('fecha_desde', '')
    fecha_hasta = request.GET.get('fecha_hasta', '')

    if estado:
        asientos = asientos.filter(estado=estado)
    if fecha_desde:
        asientos = asientos.filter(fecha__gte=fecha_desde)
    if fecha_hasta:
        asientos = asientos.filter(fecha__lte=fecha_hasta)

    context = {
        'asientos': asientos,
        'estado': estado,
        'fecha_desde': fecha_desde,
        'fecha_hasta': fecha_hasta,
    }
    return render(request, 'contabilidad/asiento_list.html', context)


@login_required
@module_required('accounting')
def asiento_create(request):
    if request.method == 'POST':
        content_type = request.content_type or ''
        if 'application/json' in content_type:
            try:
                data = json.loads(request.body)
                header = data.get('header', {})
                lines = data.get('lines', [])

                tipo_diario = get_object_or_404(TipoDiario, pk=header.get('tipo_diario'))
                numero = tipo_diario.obtener_siguiente_numero()

                asiento = AsientoContable.objects.create(
                    numero=numero,
                    tipo_diario=tipo_diario,
                    fecha=header.get('fecha'),
                    descripcion=header.get('descripcion', ''),
                    referencia=header.get('referencia', ''),
                    created_by=request.user,
                )

                for i, line in enumerate(lines, 1):
                    cuenta = get_object_or_404(CuentaContable, pk=line.get('cuenta'))
                    LineaAsiento.objects.create(
                        asiento=asiento,
                        cuenta=cuenta,
                        descripcion=line.get('descripcion', ''),
                        debito=Decimal(str(line.get('debito', '0') or '0')),
                        credito=Decimal(str(line.get('credito', '0') or '0')),
                        tercero=line.get('tercero', ''),
                        numero_linea=i,
                    )

                asiento.calcular_totales()
                return JsonResponse({
                    'success': True,
                    'redirect': f'/contabilidad/asientos/{asiento.pk}/',
                    'message': f'Asiento {asiento.numero} creado exitosamente.'
                })
            except Exception as e:
                return JsonResponse({'success': False, 'error': str(e)}, status=400)
        else:
            return JsonResponse({'success': False, 'error': 'Content type no soportado'}, status=400)

    form = AsientoContableForm()
    cuentas = CuentaContable.objects.filter(es_detalle=True, activa=True).order_by('codigo')
    tipos_diario = TipoDiario.objects.all()

    context = {
        'form': form,
        'cuentas': cuentas,
        'tipos_diario': tipos_diario,
    }
    return render(request, 'contabilidad/asiento_form.html', context)


@login_required
@module_required('accounting')
def asiento_detail(request, pk):
    asiento = get_object_or_404(
        AsientoContable.objects.select_related('tipo_diario', 'created_by'),
        pk=pk
    )
    lineas = asiento.lineas.select_related('cuenta').all()
    context = {
        'asiento': asiento,
        'lineas': lineas,
    }
    return render(request, 'contabilidad/asiento_detail.html', context)


@login_required
@module_required('accounting')
def asiento_contabilizar(request, pk):
    if request.method == 'POST':
        asiento = get_object_or_404(AsientoContable, pk=pk)
        if asiento.contabilizar():
            messages.success(request, f'Asiento {asiento.numero} contabilizado exitosamente.')
        else:
            if not asiento.esta_balanceado:
                messages.error(request, 'El asiento no esta balanceado. No se puede contabilizar.')
            elif asiento.estado != 'borrador':
                messages.warning(request, f'El asiento esta en estado "{asiento.get_estado_display()}" y no puede ser contabilizado.')
            else:
                messages.error(request, 'No se pudo contabilizar el asiento.')
    return redirect('contabilidad:asiento_detail', pk=pk)


# === REPORTES ===

@login_required
@module_required('accounting')
def balance_general(request):
    fecha_corte = request.GET.get('fecha_corte', '')

    filtro_asiento = Q(asiento__estado='contabilizado')
    if fecha_corte:
        filtro_asiento &= Q(asiento__fecha__lte=fecha_corte)

    def get_saldo_cuentas(tipo_str):
        cuentas = CuentaContable.objects.filter(
            tipo_cuenta__tipo=tipo_str,
            es_detalle=True,
            activa=True,
        ).annotate(
            total_debito=Sum('movimientos__debito', filter=filtro_asiento, default=Decimal('0')),
            total_credito=Sum('movimientos__credito', filter=filtro_asiento, default=Decimal('0')),
        )
        resultado = []
        for c in cuentas:
            td = c.total_debito or Decimal('0')
            tc = c.total_credito or Decimal('0')
            saldo = td - tc
            if saldo != 0:
                resultado.append({
                    'cuenta': c,
                    'debito': td,
                    'credito': tc,
                    'saldo': saldo,
                })
        return resultado

    activos = get_saldo_cuentas('activo')
    pasivos = get_saldo_cuentas('pasivo')
    patrimonio = get_saldo_cuentas('patrimonio')

    total_activos = sum(c['saldo'] for c in activos)
    total_pasivos = sum(abs(c['saldo']) for c in pasivos)
    total_patrimonio = sum(abs(c['saldo']) for c in patrimonio)

    context = {
        'activos': activos,
        'pasivos': pasivos,
        'patrimonio': patrimonio,
        'total_activos': total_activos,
        'total_pasivos': total_pasivos,
        'total_patrimonio': total_patrimonio,
        'fecha_corte': fecha_corte,
    }
    return render(request, 'contabilidad/balance_general.html', context)


@login_required
@module_required('accounting')
def estado_resultados(request):
    fecha_desde = request.GET.get('fecha_desde', '')
    fecha_hasta = request.GET.get('fecha_hasta', '')

    filtro_asiento = Q(asiento__estado='contabilizado')
    if fecha_desde:
        filtro_asiento &= Q(asiento__fecha__gte=fecha_desde)
    if fecha_hasta:
        filtro_asiento &= Q(asiento__fecha__lte=fecha_hasta)

    def get_saldo_cuentas(tipo_str):
        cuentas = CuentaContable.objects.filter(
            tipo_cuenta__tipo=tipo_str,
            es_detalle=True,
            activa=True,
        ).annotate(
            total_debito=Sum('movimientos__debito', filter=filtro_asiento, default=Decimal('0')),
            total_credito=Sum('movimientos__credito', filter=filtro_asiento, default=Decimal('0')),
        )
        resultado = []
        for c in cuentas:
            td = c.total_debito or Decimal('0')
            tc = c.total_credito or Decimal('0')
            if tipo_str == 'ingreso':
                saldo = tc - td
            else:
                saldo = td - tc
            if saldo != 0:
                resultado.append({
                    'cuenta': c,
                    'debito': td,
                    'credito': tc,
                    'saldo': saldo,
                })
        return resultado

    ingresos = get_saldo_cuentas('ingreso')
    gastos = get_saldo_cuentas('gasto')
    costos = get_saldo_cuentas('costo')

    total_ingresos = sum(c['saldo'] for c in ingresos)
    total_gastos = sum(c['saldo'] for c in gastos)
    total_costos = sum(c['saldo'] for c in costos)
    utilidad = total_ingresos - total_gastos - total_costos

    context = {
        'ingresos': ingresos,
        'gastos': gastos,
        'costos': costos,
        'total_ingresos': total_ingresos,
        'total_gastos': total_gastos,
        'total_costos': total_costos,
        'utilidad': utilidad,
        'fecha_desde': fecha_desde,
        'fecha_hasta': fecha_hasta,
    }
    return render(request, 'contabilidad/estado_resultados.html', context)


@login_required
@module_required('accounting')
def libro_diario(request):
    fecha_desde = request.GET.get('fecha_desde', '')
    fecha_hasta = request.GET.get('fecha_hasta', '')

    asientos = AsientoContable.objects.filter(
        estado='contabilizado'
    ).select_related('tipo_diario').prefetch_related('lineas__cuenta').order_by('fecha', 'numero')

    if fecha_desde:
        asientos = asientos.filter(fecha__gte=fecha_desde)
    if fecha_hasta:
        asientos = asientos.filter(fecha__lte=fecha_hasta)

    total_debito = asientos.aggregate(t=Sum('total_debito'))['t'] or Decimal('0')
    total_credito = asientos.aggregate(t=Sum('total_credito'))['t'] or Decimal('0')

    context = {
        'asientos': asientos,
        'fecha_desde': fecha_desde,
        'fecha_hasta': fecha_hasta,
        'total_debito': total_debito,
        'total_credito': total_credito,
    }
    return render(request, 'contabilidad/libro_diario.html', context)


@login_required
@module_required('accounting')
def libro_mayor(request):
    cuenta_id = request.GET.get('cuenta', '')
    fecha_desde = request.GET.get('fecha_desde', '')
    fecha_hasta = request.GET.get('fecha_hasta', '')

    cuentas = CuentaContable.objects.filter(es_detalle=True, activa=True).order_by('codigo')
    movimientos = []
    cuenta_seleccionada = None
    saldo_acumulado = Decimal('0')
    total_debito = Decimal('0')
    total_credito = Decimal('0')

    if cuenta_id:
        cuenta_seleccionada = get_object_or_404(CuentaContable, pk=cuenta_id)
        lineas = LineaAsiento.objects.filter(
            cuenta=cuenta_seleccionada,
            asiento__estado='contabilizado'
        ).select_related('asiento', 'asiento__tipo_diario').order_by('asiento__fecha', 'asiento__numero')

        if fecha_desde:
            lineas = lineas.filter(asiento__fecha__gte=fecha_desde)
        if fecha_hasta:
            lineas = lineas.filter(asiento__fecha__lte=fecha_hasta)

        for linea in lineas:
            saldo_acumulado += linea.debito - linea.credito
            total_debito += linea.debito
            total_credito += linea.credito
            movimientos.append({
                'fecha': linea.asiento.fecha,
                'numero': linea.asiento.numero,
                'descripcion': linea.descripcion or linea.asiento.descripcion,
                'debito': linea.debito,
                'credito': linea.credito,
                'saldo': saldo_acumulado,
                'tercero': linea.tercero,
            })

    context = {
        'cuentas': cuentas,
        'cuenta_seleccionada': cuenta_seleccionada,
        'cuenta_id': cuenta_id,
        'movimientos': movimientos,
        'fecha_desde': fecha_desde,
        'fecha_hasta': fecha_hasta,
        'total_debito': total_debito,
        'total_credito': total_credito,
        'saldo_final': saldo_acumulado,
    }
    return render(request, 'contabilidad/libro_mayor.html', context)
