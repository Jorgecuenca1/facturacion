from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.utils import timezone
from pos.decorators import module_required
from .models import (
    TipoEmpleado, Empleado, ConceptoNomina, PeriodoNomina, Nomina, DetalleNomina
)
from .forms import (
    TipoEmpleadoForm, EmpleadoForm, ConceptoNominaForm, PeriodoNominaForm
)


# === DASHBOARD ===

@login_required
@module_required('hr')
def dashboard(request):
    today = timezone.now().date()
    total_empleados = Empleado.objects.filter(activo=True).count()

    # Periodo actual (el mas reciente no cerrado)
    periodo_actual = PeriodoNomina.objects.filter(cerrado=False).order_by('-fecha_inicio').first()

    # Nominas pendientes (borrador o calculada)
    nominas_pendientes = Nomina.objects.filter(
        estado__in=['borrador', 'calculada']
    ).count()

    # Total nomina del mes actual
    month_start = today.replace(day=1)
    total_nomina_mes = Nomina.objects.filter(
        periodo__fecha_inicio__gte=month_start,
        estado__in=['calculada', 'aprobada', 'pagada']
    ).aggregate(total=Sum('neto_pagar'))['total'] or 0

    # Nominas recientes
    nominas_recientes = Nomina.objects.select_related('empleado', 'periodo').order_by('-created_at')[:10]

    # Empleados recientes
    empleados_recientes = Empleado.objects.filter(activo=True).order_by('-fecha_ingreso')[:5]

    context = {
        'total_empleados': total_empleados,
        'periodo_actual': periodo_actual,
        'nominas_pendientes': nominas_pendientes,
        'total_nomina_mes': total_nomina_mes,
        'nominas_recientes': nominas_recientes,
        'empleados_recientes': empleados_recientes,
    }
    return render(request, 'nomina/dashboard.html', context)


# === EMPLEADOS ===

@login_required
@module_required('hr')
def empleado_list(request):
    search = request.GET.get('search', '')
    empleados = Empleado.objects.select_related('tipo_empleado').all()
    if search:
        empleados = empleados.filter(
            Q(nombres__icontains=search) |
            Q(apellidos__icontains=search) |
            Q(numero_documento__icontains=search) |
            Q(cargo__icontains=search)
        )
    context = {
        'empleados': empleados,
        'search': search,
    }
    return render(request, 'nomina/empleado_list.html', context)


@login_required
@module_required('hr')
def empleado_create(request):
    if request.method == 'POST':
        form = EmpleadoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Empleado creado exitosamente.')
            return redirect('nomina:empleado_list')
    else:
        form = EmpleadoForm()
    context = {
        'form': form,
        'title': 'Nuevo Empleado',
    }
    return render(request, 'nomina/empleado_form.html', context)


@login_required
@module_required('hr')
def empleado_edit(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    if request.method == 'POST':
        form = EmpleadoForm(request.POST, instance=empleado)
        if form.is_valid():
            form.save()
            messages.success(request, 'Empleado actualizado exitosamente.')
            return redirect('nomina:empleado_detail', pk=empleado.pk)
    else:
        form = EmpleadoForm(instance=empleado)
    context = {
        'form': form,
        'title': f'Editar Empleado: {empleado.nombre_completo}',
        'empleado': empleado,
    }
    return render(request, 'nomina/empleado_form.html', context)


@login_required
@module_required('hr')
def empleado_detail(request, pk):
    empleado = get_object_or_404(Empleado.objects.select_related('tipo_empleado'), pk=pk)
    nominas = Nomina.objects.filter(empleado=empleado).select_related('periodo').order_by('-periodo__fecha_inicio')[:12]
    context = {
        'empleado': empleado,
        'nominas': nominas,
    }
    return render(request, 'nomina/empleado_detail.html', context)


# === TIPOS DE EMPLEADO ===

@login_required
@module_required('hr')
def tipo_empleado_list(request):
    tipos = TipoEmpleado.objects.all()
    return render(request, 'nomina/tipo_empleado_list.html', {'tipos': tipos})


@login_required
@module_required('hr')
def tipo_empleado_create(request):
    if request.method == 'POST':
        form = TipoEmpleadoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tipo de empleado creado exitosamente.')
            return redirect('nomina:tipo_empleado_list')
    else:
        form = TipoEmpleadoForm()
    context = {
        'form': form,
        'title': 'Nuevo Tipo de Empleado',
    }
    return render(request, 'nomina/tipo_empleado_form.html', context)


@login_required
@module_required('hr')
def tipo_empleado_edit(request, pk):
    tipo = get_object_or_404(TipoEmpleado, pk=pk)
    if request.method == 'POST':
        form = TipoEmpleadoForm(request.POST, instance=tipo)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tipo de empleado actualizado exitosamente.')
            return redirect('nomina:tipo_empleado_list')
    else:
        form = TipoEmpleadoForm(instance=tipo)
    context = {
        'form': form,
        'title': f'Editar Tipo: {tipo.nombre}',
    }
    return render(request, 'nomina/tipo_empleado_form.html', context)


# === CONCEPTOS DE NOMINA ===

@login_required
@module_required('hr')
def concepto_list(request):
    conceptos = ConceptoNomina.objects.all()
    return render(request, 'nomina/concepto_list.html', {'conceptos': conceptos})


@login_required
@module_required('hr')
def concepto_create(request):
    if request.method == 'POST':
        form = ConceptoNominaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Concepto creado exitosamente.')
            return redirect('nomina:concepto_list')
    else:
        form = ConceptoNominaForm()
    context = {
        'form': form,
        'title': 'Nuevo Concepto de Nomina',
    }
    return render(request, 'nomina/concepto_form.html', context)


@login_required
@module_required('hr')
def concepto_edit(request, pk):
    concepto = get_object_or_404(ConceptoNomina, pk=pk)
    if request.method == 'POST':
        form = ConceptoNominaForm(request.POST, instance=concepto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Concepto actualizado exitosamente.')
            return redirect('nomina:concepto_list')
    else:
        form = ConceptoNominaForm(instance=concepto)
    context = {
        'form': form,
        'title': f'Editar Concepto: {concepto.nombre}',
    }
    return render(request, 'nomina/concepto_form.html', context)


# === PERIODOS DE NOMINA ===

@login_required
@module_required('hr')
def periodo_list(request):
    periodos = PeriodoNomina.objects.annotate(
        total_nominas=Count('nomina'),
        total_valor=Sum('nomina__neto_pagar'),
    ).all()
    return render(request, 'nomina/periodo_list.html', {'periodos': periodos})


@login_required
@module_required('hr')
def periodo_create(request):
    if request.method == 'POST':
        form = PeriodoNominaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Periodo creado exitosamente.')
            return redirect('nomina:periodo_list')
    else:
        form = PeriodoNominaForm()
    context = {
        'form': form,
        'title': 'Nuevo Periodo de Nomina',
    }
    return render(request, 'nomina/periodo_form.html', context)


# === GENERACION DE NOMINA ===

@login_required
@module_required('hr')
def nomina_generar(request, periodo_pk):
    periodo = get_object_or_404(PeriodoNomina, pk=periodo_pk)
    empleados_activos = Empleado.objects.filter(activo=True).select_related('tipo_empleado')

    if periodo.cerrado:
        messages.error(request, 'Este periodo ya esta cerrado. No se pueden generar nominas.')
        return redirect('nomina:periodo_list')

    # Empleados que ya tienen nomina en este periodo
    empleados_con_nomina = Nomina.objects.filter(periodo=periodo).values_list('empleado_id', flat=True)
    empleados_pendientes = empleados_activos.exclude(pk__in=empleados_con_nomina)

    if request.method == 'POST':
        conceptos_obligatorios = ConceptoNomina.objects.filter(obligatorio=True, activo=True)
        conceptos_devengados = conceptos_obligatorios.filter(tipo='devengado')
        conceptos_deducciones = conceptos_obligatorios.filter(tipo='deduccion')
        conceptos_aportes = ConceptoNomina.objects.filter(tipo='aporte', activo=True)

        count = 0
        for empleado in empleados_pendientes:
            nomina = Nomina.objects.create(
                periodo=periodo,
                empleado=empleado,
            )

            salario = empleado.salario_base

            # Devengados obligatorios
            for concepto in conceptos_devengados:
                if concepto.codigo == 'DEV001':
                    # Salario basico
                    DetalleNomina.objects.create(
                        nomina=nomina,
                        concepto=concepto,
                        cantidad=1,
                        base=salario,
                        valor=salario,
                    )
                elif concepto.codigo == 'DEV002':
                    # Auxilio de transporte: solo si salario <= 2 SMLMV
                    # Referencia SMLMV 2026 aproximado
                    if salario <= Decimal('2600000'):
                        DetalleNomina.objects.create(
                            nomina=nomina,
                            concepto=concepto,
                            cantidad=1,
                            base=salario,
                            valor=concepto.valor_defecto,
                        )
                else:
                    if concepto.es_porcentaje:
                        valor = salario * concepto.porcentaje_defecto / Decimal('100')
                    else:
                        valor = concepto.valor_defecto
                    DetalleNomina.objects.create(
                        nomina=nomina,
                        concepto=concepto,
                        cantidad=1,
                        base=salario,
                        valor=valor,
                    )

            # Deducciones obligatorias
            for concepto in conceptos_deducciones:
                if concepto.es_porcentaje:
                    valor = salario * concepto.porcentaje_defecto / Decimal('100')
                else:
                    valor = concepto.valor_defecto
                DetalleNomina.objects.create(
                    nomina=nomina,
                    concepto=concepto,
                    cantidad=1,
                    base=salario,
                    valor=valor,
                )

            # Aportes patronales (si aplica seguridad social)
            if empleado.tipo_empleado.aplica_seguridad_social:
                for concepto in conceptos_aportes:
                    if concepto.es_porcentaje:
                        valor = salario * concepto.porcentaje_defecto / Decimal('100')
                    else:
                        valor = concepto.valor_defecto
                    DetalleNomina.objects.create(
                        nomina=nomina,
                        concepto=concepto,
                        cantidad=1,
                        base=salario,
                        valor=valor,
                    )

            nomina.calcular_totales()
            count += 1

        messages.success(request, f'Se generaron {count} nominas para el periodo {periodo.nombre}.')
        return redirect('nomina:nomina_list_periodo', periodo_pk=periodo.pk)

    context = {
        'periodo': periodo,
        'empleados_pendientes': empleados_pendientes,
        'empleados_con_nomina_count': len(empleados_con_nomina),
    }
    return render(request, 'nomina/nomina_generar.html', context)


# === NOMINAS ===

@login_required
@module_required('hr')
def nomina_list(request):
    periodo_pk = request.GET.get('periodo', '')
    estado = request.GET.get('estado', '')

    nominas = Nomina.objects.select_related('empleado', 'periodo').all()

    if periodo_pk:
        nominas = nominas.filter(periodo_id=periodo_pk)

    if estado:
        nominas = nominas.filter(estado=estado)

    periodos = PeriodoNomina.objects.all()

    context = {
        'nominas': nominas,
        'periodos': periodos,
        'periodo_selected': periodo_pk,
        'estado_selected': estado,
    }
    return render(request, 'nomina/nomina_list.html', context)


@login_required
@module_required('hr')
def nomina_list_periodo(request, periodo_pk):
    periodo = get_object_or_404(PeriodoNomina, pk=periodo_pk)
    estado = request.GET.get('estado', '')
    nominas = Nomina.objects.filter(periodo=periodo).select_related('empleado')

    if estado:
        nominas = nominas.filter(estado=estado)

    context = {
        'nominas': nominas,
        'periodo': periodo,
        'estado_selected': estado,
        'periodos': PeriodoNomina.objects.all(),
        'periodo_selected': str(periodo.pk),
    }
    return render(request, 'nomina/nomina_list.html', context)


@login_required
@module_required('hr')
def nomina_detail(request, pk):
    nomina = get_object_or_404(
        Nomina.objects.select_related('empleado', 'periodo', 'empleado__tipo_empleado'),
        pk=pk
    )
    detalles = nomina.detalles.select_related('concepto').all()
    devengados = detalles.filter(concepto__tipo='devengado')
    deducciones = detalles.filter(concepto__tipo='deduccion')
    aportes = detalles.filter(concepto__tipo='aporte')

    context = {
        'nomina': nomina,
        'devengados': devengados,
        'deducciones': deducciones,
        'aportes': aportes,
    }
    return render(request, 'nomina/nomina_detail.html', context)


@login_required
@module_required('hr')
def nomina_aprobar(request, pk):
    nomina = get_object_or_404(Nomina, pk=pk)
    if request.method == 'POST':
        if nomina.estado in ['borrador', 'calculada']:
            nomina.estado = 'aprobada'
            nomina.save()
            messages.success(request, f'Nomina de {nomina.empleado.nombre_completo} aprobada.')
        else:
            messages.error(request, 'Solo se pueden aprobar nominas en estado borrador o calculada.')
    return redirect('nomina:nomina_detail', pk=nomina.pk)


@login_required
@module_required('hr')
def nomina_pagar(request, pk):
    nomina = get_object_or_404(Nomina, pk=pk)
    if request.method == 'POST':
        if nomina.estado == 'aprobada':
            nomina.estado = 'pagada'
            nomina.save()
            messages.success(request, f'Nomina de {nomina.empleado.nombre_completo} marcada como pagada.')
        else:
            messages.error(request, 'Solo se pueden pagar nominas en estado aprobada.')
    return redirect('nomina:nomina_detail', pk=nomina.pk)
