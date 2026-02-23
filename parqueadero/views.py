from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from django.utils import timezone
from pos.decorators import module_required
from .models import (
    TipoVehiculo, Vehiculo, EspacioParqueadero, TicketParqueadero, AbonoMensual
)
from .forms import (
    TipoVehiculoForm, VehiculoForm, EspacioForm, TicketEntradaForm, AbonoMensualForm
)


# === DASHBOARD ===

@login_required
@module_required('parking')
def dashboard(request):
    total_espacios = EspacioParqueadero.objects.filter(activo=True).count()
    espacios_libres = EspacioParqueadero.objects.filter(activo=True, estado='libre').count()
    espacios_ocupados = EspacioParqueadero.objects.filter(activo=True, estado='ocupado').count()
    espacios_reservados = EspacioParqueadero.objects.filter(activo=True, estado='reservado').count()
    espacios_mantenimiento = EspacioParqueadero.objects.filter(activo=True, estado='mantenimiento').count()

    tickets_activos = TicketParqueadero.objects.filter(estado='activo').count()

    # Ingresos del dia
    hoy = timezone.now().date()
    ingresos_hoy = TicketParqueadero.objects.filter(
        estado='cerrado', salida__date=hoy
    ).aggregate(total=Sum('valor'))['total'] or Decimal('0')

    # Espacios para la grilla
    espacios = EspacioParqueadero.objects.filter(activo=True).select_related('tipo_vehiculo')

    # Tickets activos recientes
    tickets_recientes = TicketParqueadero.objects.filter(
        estado='activo'
    ).select_related('tipo_vehiculo', 'espacio')[:10]

    context = {
        'total_espacios': total_espacios,
        'espacios_libres': espacios_libres,
        'espacios_ocupados': espacios_ocupados,
        'espacios_reservados': espacios_reservados,
        'espacios_mantenimiento': espacios_mantenimiento,
        'tickets_activos': tickets_activos,
        'ingresos_hoy': ingresos_hoy,
        'espacios': espacios,
        'tickets_recientes': tickets_recientes,
    }
    return render(request, 'parqueadero/dashboard.html', context)


# === TIPOS DE VEHICULO ===

@login_required
@module_required('parking')
def tipo_vehiculo_list(request):
    tipos = TipoVehiculo.objects.all()
    return render(request, 'parqueadero/tipo_vehiculo_list.html', {'tipos': tipos})


@login_required
@module_required('parking')
def tipo_vehiculo_create(request):
    if request.method == 'POST':
        form = TipoVehiculoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tipo de vehiculo creado correctamente.')
            return redirect('parqueadero:tipo_vehiculo_list')
    else:
        form = TipoVehiculoForm()
    return render(request, 'parqueadero/tipo_vehiculo_form.html', {
        'form': form, 'titulo': 'Nuevo Tipo de Vehiculo'
    })


@login_required
@module_required('parking')
def tipo_vehiculo_edit(request, pk):
    tipo = get_object_or_404(TipoVehiculo, pk=pk)
    if request.method == 'POST':
        form = TipoVehiculoForm(request.POST, instance=tipo)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tipo de vehiculo actualizado correctamente.')
            return redirect('parqueadero:tipo_vehiculo_list')
    else:
        form = TipoVehiculoForm(instance=tipo)
    return render(request, 'parqueadero/tipo_vehiculo_form.html', {
        'form': form, 'titulo': 'Editar Tipo de Vehiculo', 'editando': True
    })


# === ESPACIOS ===

@login_required
@module_required('parking')
def espacio_list(request):
    espacios = EspacioParqueadero.objects.all().select_related('tipo_vehiculo')
    return render(request, 'parqueadero/espacio_list.html', {'espacios': espacios})


@login_required
@module_required('parking')
def espacio_create(request):
    if request.method == 'POST':
        form = EspacioForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Espacio creado correctamente.')
            return redirect('parqueadero:espacio_list')
    else:
        form = EspacioForm()
    return render(request, 'parqueadero/espacio_form.html', {
        'form': form, 'titulo': 'Nuevo Espacio'
    })


@login_required
@module_required('parking')
def espacio_edit(request, pk):
    espacio = get_object_or_404(EspacioParqueadero, pk=pk)
    if request.method == 'POST':
        form = EspacioForm(request.POST, instance=espacio)
        if form.is_valid():
            form.save()
            messages.success(request, 'Espacio actualizado correctamente.')
            return redirect('parqueadero:espacio_list')
    else:
        form = EspacioForm(instance=espacio)
    return render(request, 'parqueadero/espacio_form.html', {
        'form': form, 'titulo': 'Editar Espacio', 'editando': True
    })


# === VEHICULOS ===

@login_required
@module_required('parking')
def vehiculo_list(request):
    query = request.GET.get('q', '')
    vehiculos = Vehiculo.objects.all().select_related('tipo', 'propietario')
    if query:
        vehiculos = vehiculos.filter(
            Q(placa__icontains=query) |
            Q(marca__icontains=query) |
            Q(color__icontains=query)
        )
    return render(request, 'parqueadero/vehiculo_list.html', {
        'vehiculos': vehiculos, 'query': query
    })


@login_required
@module_required('parking')
def vehiculo_create(request):
    if request.method == 'POST':
        form = VehiculoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Vehiculo registrado correctamente.')
            return redirect('parqueadero:vehiculo_list')
    else:
        form = VehiculoForm()
    return render(request, 'parqueadero/vehiculo_form.html', {
        'form': form, 'titulo': 'Nuevo Vehiculo'
    })


@login_required
@module_required('parking')
def vehiculo_edit(request, pk):
    vehiculo = get_object_or_404(Vehiculo, pk=pk)
    if request.method == 'POST':
        form = VehiculoForm(request.POST, instance=vehiculo)
        if form.is_valid():
            form.save()
            messages.success(request, 'Vehiculo actualizado correctamente.')
            return redirect('parqueadero:vehiculo_list')
    else:
        form = VehiculoForm(instance=vehiculo)
    return render(request, 'parqueadero/vehiculo_form.html', {
        'form': form, 'titulo': 'Editar Vehiculo', 'editando': True
    })


# === TICKETS ===

@login_required
@module_required('parking')
def ticket_entrada(request):
    if request.method == 'POST':
        form = TicketEntradaForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.numero_ticket = TicketParqueadero.generate_numero()
            ticket.placa = ticket.placa.upper().strip()
            ticket.created_by = request.user

            # Auto-find or create Vehiculo by placa
            vehiculo, created = Vehiculo.objects.get_or_create(
                placa=ticket.placa,
                defaults={'tipo': ticket.tipo_vehiculo}
            )
            ticket.vehiculo = vehiculo

            # Si se selecciono un espacio, marcarlo como ocupado
            if ticket.espacio:
                espacio = ticket.espacio
                espacio.estado = 'ocupado'
                espacio.save()

            ticket.save()

            if created:
                messages.info(request, f'Vehiculo con placa {ticket.placa} registrado automaticamente.')
            messages.success(request, f'Ticket {ticket.numero_ticket} creado. Entrada registrada.')
            return redirect('parqueadero:ticket_list')
    else:
        form = TicketEntradaForm()

    ahora = timezone.now()
    return render(request, 'parqueadero/ticket_entrada.html', {
        'form': form, 'ahora': ahora
    })


@login_required
@module_required('parking')
def ticket_salida(request, pk):
    ticket = get_object_or_404(TicketParqueadero, pk=pk, estado='activo')

    if request.method == 'POST':
        ticket.salida = timezone.now()
        horas, valor = ticket.calcular_valor()
        ticket.horas = horas
        ticket.valor = valor
        ticket.estado = 'cerrado'
        ticket.save()

        # Liberar el espacio
        if ticket.espacio:
            espacio = ticket.espacio
            espacio.estado = 'libre'
            espacio.save()

        messages.success(
            request,
            f'Ticket {ticket.numero_ticket} cerrado. '
            f'Total: ${valor:,.0f} ({horas} horas)'
        )
        return redirect('parqueadero:ticket_list')

    # Para GET, calcular valores estimados
    horas_estimadas, valor_estimado = ticket.calcular_valor()
    ahora = timezone.now()

    return render(request, 'parqueadero/ticket_salida.html', {
        'ticket': ticket,
        'horas_estimadas': horas_estimadas,
        'valor_estimado': valor_estimado,
        'ahora': ahora,
    })


@login_required
@module_required('parking')
def ticket_list(request):
    estado_filter = request.GET.get('estado', 'activo')
    tickets = TicketParqueadero.objects.all().select_related(
        'vehiculo', 'tipo_vehiculo', 'espacio', 'created_by'
    )
    if estado_filter:
        tickets = tickets.filter(estado=estado_filter)

    return render(request, 'parqueadero/ticket_list.html', {
        'tickets': tickets, 'estado_filter': estado_filter
    })


# === ABONOS MENSUALES ===

@login_required
@module_required('parking')
def abono_list(request):
    abonos = AbonoMensual.objects.all().select_related('vehiculo', 'espacio')
    return render(request, 'parqueadero/abono_list.html', {'abonos': abonos})


@login_required
@module_required('parking')
def abono_create(request):
    if request.method == 'POST':
        form = AbonoMensualForm(request.POST)
        if form.is_valid():
            abono = form.save(commit=False)
            if abono.pagado and not abono.fecha_pago:
                abono.fecha_pago = timezone.now()
            abono.save()

            # Si tiene espacio asignado, reservarlo
            if abono.espacio and abono.pagado:
                abono.espacio.estado = 'reservado'
                abono.espacio.save()

            messages.success(request, 'Abono mensual creado correctamente.')
            return redirect('parqueadero:abono_list')
    else:
        form = AbonoMensualForm()
    return render(request, 'parqueadero/abono_form.html', {
        'form': form, 'titulo': 'Nuevo Abono Mensual'
    })
