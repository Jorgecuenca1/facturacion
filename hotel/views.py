from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from django.utils import timezone

from pos.decorators import module_required
from pos.models import Product

from .models import (
    TipoHabitacion, Habitacion, Huesped, Reserva,
    Hospedaje, ConsumoHabitacion, PagoHotel
)
from .forms import (
    TipoHabitacionForm, HabitacionForm, HuespedForm,
    ReservaForm, ConsumoForm, PagoHotelForm
)


# === DASHBOARD ===

@login_required
@module_required('hotel')
def dashboard(request):
    total_habitaciones = Habitacion.objects.filter(activa=True).count()
    ocupadas = Habitacion.objects.filter(activa=True, estado='ocupada').count()
    disponibles = Habitacion.objects.filter(activa=True, estado='disponible').count()
    reservas_pendientes = Reserva.objects.filter(estado='pendiente').count()

    today = timezone.now().date()
    ingresos_hoy = PagoHotel.objects.filter(
        fecha__date=today
    ).aggregate(total=Sum('monto'))['total'] or Decimal('0')

    hospedajes_recientes = Hospedaje.objects.filter(
        estado='en_curso'
    ).select_related('huesped', 'habitacion')[:10]

    habitaciones = Habitacion.objects.filter(activa=True).select_related('tipo')

    context = {
        'total_habitaciones': total_habitaciones,
        'ocupadas': ocupadas,
        'disponibles': disponibles,
        'reservas_pendientes': reservas_pendientes,
        'ingresos_hoy': ingresos_hoy,
        'hospedajes_recientes': hospedajes_recientes,
        'habitaciones': habitaciones,
    }
    return render(request, 'hotel/dashboard.html', context)


# === TIPOS DE HABITACION ===

@login_required
@module_required('hotel')
def tipo_habitacion_list(request):
    tipos = TipoHabitacion.objects.all()
    return render(request, 'hotel/tipo_habitacion_list.html', {'tipos': tipos})


@login_required
@module_required('hotel')
def tipo_habitacion_create(request):
    if request.method == 'POST':
        form = TipoHabitacionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tipo de habitacion creado exitosamente')
            return redirect('hotel:tipo_habitacion_list')
    else:
        form = TipoHabitacionForm()
    return render(request, 'hotel/tipo_habitacion_form.html', {
        'form': form, 'title': 'Nuevo Tipo de Habitacion'
    })


@login_required
@module_required('hotel')
def tipo_habitacion_edit(request, pk):
    tipo = get_object_or_404(TipoHabitacion, pk=pk)
    if request.method == 'POST':
        form = TipoHabitacionForm(request.POST, instance=tipo)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tipo de habitacion actualizado')
            return redirect('hotel:tipo_habitacion_list')
    else:
        form = TipoHabitacionForm(instance=tipo)
    return render(request, 'hotel/tipo_habitacion_form.html', {
        'form': form, 'title': 'Editar Tipo de Habitacion'
    })


# === HABITACIONES ===

@login_required
@module_required('hotel')
def habitacion_list(request):
    habitaciones = Habitacion.objects.select_related('tipo').all()
    estado_filter = request.GET.get('estado', '')
    if estado_filter:
        habitaciones = habitaciones.filter(estado=estado_filter)
    context = {
        'habitaciones': habitaciones,
        'estado_filter': estado_filter,
        'estados': Habitacion.ESTADO_CHOICES,
    }
    return render(request, 'hotel/habitacion_list.html', context)


@login_required
@module_required('hotel')
def habitacion_create(request):
    if request.method == 'POST':
        form = HabitacionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Habitacion creada exitosamente')
            return redirect('hotel:habitacion_list')
    else:
        form = HabitacionForm()
    return render(request, 'hotel/habitacion_form.html', {
        'form': form, 'title': 'Nueva Habitacion'
    })


@login_required
@module_required('hotel')
def habitacion_edit(request, pk):
    habitacion = get_object_or_404(Habitacion, pk=pk)
    if request.method == 'POST':
        form = HabitacionForm(request.POST, instance=habitacion)
        if form.is_valid():
            form.save()
            messages.success(request, 'Habitacion actualizada')
            return redirect('hotel:habitacion_list')
    else:
        form = HabitacionForm(instance=habitacion)
    return render(request, 'hotel/habitacion_form.html', {
        'form': form, 'title': f'Editar Habitacion {habitacion.numero}'
    })


# === HUESPEDES ===

@login_required
@module_required('hotel')
def huesped_list(request):
    huespedes = Huesped.objects.all()
    search = request.GET.get('search', '')
    if search:
        huespedes = huespedes.filter(
            Q(nombre__icontains=search) | Q(documento__icontains=search)
        )
    return render(request, 'hotel/huesped_list.html', {
        'huespedes': huespedes, 'search': search
    })


@login_required
@module_required('hotel')
def huesped_create(request):
    if request.method == 'POST':
        form = HuespedForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Huesped registrado exitosamente')
            return redirect('hotel:huesped_list')
    else:
        form = HuespedForm()
    return render(request, 'hotel/huesped_form.html', {
        'form': form, 'title': 'Nuevo Huesped'
    })


@login_required
@module_required('hotel')
def huesped_edit(request, pk):
    huesped = get_object_or_404(Huesped, pk=pk)
    if request.method == 'POST':
        form = HuespedForm(request.POST, instance=huesped)
        if form.is_valid():
            form.save()
            messages.success(request, 'Huesped actualizado')
            return redirect('hotel:huesped_list')
    else:
        form = HuespedForm(instance=huesped)
    return render(request, 'hotel/huesped_form.html', {
        'form': form, 'title': 'Editar Huesped'
    })


# === RESERVAS ===

@login_required
@module_required('hotel')
def reserva_list(request):
    reservas = Reserva.objects.select_related('huesped', 'habitacion').all()
    estado_filter = request.GET.get('estado', '')
    if estado_filter:
        reservas = reservas.filter(estado=estado_filter)
    context = {
        'reservas': reservas,
        'estado_filter': estado_filter,
        'estados': Reserva.ESTADO_CHOICES,
    }
    return render(request, 'hotel/reserva_list.html', context)


@login_required
@module_required('hotel')
def reserva_create(request):
    if request.method == 'POST':
        form = ReservaForm(request.POST)
        if form.is_valid():
            reserva = form.save(commit=False)
            reserva.numero_reserva = Reserva.generate_numero()
            reserva.created_by = request.user
            reserva.save()
            messages.success(request, f'Reserva {reserva.numero_reserva} creada exitosamente')
            return redirect('hotel:reserva_detail', pk=reserva.pk)
    else:
        form = ReservaForm()
    return render(request, 'hotel/reserva_form.html', {
        'form': form, 'title': 'Nueva Reserva'
    })


@login_required
@module_required('hotel')
def reserva_detail(request, pk):
    reserva = get_object_or_404(
        Reserva.objects.select_related('huesped', 'habitacion', 'habitacion__tipo', 'created_by'),
        pk=pk
    )
    return render(request, 'hotel/reserva_detail.html', {'reserva': reserva})


@login_required
@module_required('hotel')
def reserva_confirmar(request, pk):
    if request.method == 'POST':
        reserva = get_object_or_404(Reserva, pk=pk)
        reserva.estado = 'confirmada'
        reserva.save()
        messages.success(request, f'Reserva {reserva.numero_reserva} confirmada')
    return redirect('hotel:reserva_detail', pk=pk)


@login_required
@module_required('hotel')
def reserva_cancelar(request, pk):
    if request.method == 'POST':
        reserva = get_object_or_404(Reserva, pk=pk)
        reserva.estado = 'cancelada'
        reserva.save()
        messages.success(request, f'Reserva {reserva.numero_reserva} cancelada')
    return redirect('hotel:reserva_detail', pk=pk)


@login_required
@module_required('hotel')
def reserva_checkin(request, pk):
    if request.method == 'POST':
        reserva = get_object_or_404(Reserva, pk=pk)

        # Crear hospedaje a partir de la reserva
        hospedaje = Hospedaje.objects.create(
            numero_hospedaje=Hospedaje.generate_numero(),
            reserva=reserva,
            huesped=reserva.huesped,
            habitacion=reserva.habitacion,
            fecha_checkin=timezone.now(),
            precio_total=reserva.precio_total or Decimal('0'),
            created_by=request.user,
        )

        # Marcar habitacion como ocupada
        reserva.habitacion.estado = 'ocupada'
        reserva.habitacion.save()

        # Actualizar estado de la reserva
        reserva.estado = 'checkin'
        reserva.save()

        messages.success(
            request,
            f'Check-in realizado. Hospedaje {hospedaje.numero_hospedaje} creado.'
        )
        return redirect('hotel:hospedaje_detail', pk=hospedaje.pk)
    return redirect('hotel:reserva_detail', pk=pk)


# === HOSPEDAJES ===

@login_required
@module_required('hotel')
def hospedaje_list(request):
    hospedajes = Hospedaje.objects.select_related(
        'huesped', 'habitacion', 'reserva'
    ).all()
    estado_filter = request.GET.get('estado', 'en_curso')
    if estado_filter:
        hospedajes = hospedajes.filter(estado=estado_filter)
    context = {
        'hospedajes': hospedajes,
        'estado_filter': estado_filter,
    }
    return render(request, 'hotel/hospedaje_list.html', context)


@login_required
@module_required('hotel')
def hospedaje_detail(request, pk):
    hospedaje = get_object_or_404(
        Hospedaje.objects.select_related('huesped', 'habitacion', 'habitacion__tipo', 'reserva'),
        pk=pk
    )
    consumos = hospedaje.consumos.select_related('producto', 'registrado_por').all()
    pagos = hospedaje.pagos.select_related('registrado_por').all()

    context = {
        'hospedaje': hospedaje,
        'consumos': consumos,
        'pagos': pagos,
    }
    return render(request, 'hotel/hospedaje_detail.html', context)


@login_required
@module_required('hotel')
def hospedaje_consumo_add(request, pk):
    hospedaje = get_object_or_404(Hospedaje, pk=pk)
    if request.method == 'POST':
        form = ConsumoForm(request.POST)
        if form.is_valid():
            consumo = form.save(commit=False)
            consumo.hospedaje = hospedaje
            consumo.precio_unitario = consumo.producto.price
            consumo.subtotal = consumo.precio_unitario * consumo.cantidad
            consumo.registrado_por = request.user
            consumo.save()

            # Descontar stock del producto
            producto = consumo.producto
            producto.stock_quantity = max(0, producto.stock_quantity - consumo.cantidad)
            producto.save(update_fields=['stock_quantity'])

            messages.success(request, f'Consumo registrado: {consumo.producto.name} x{consumo.cantidad}')
            return redirect('hotel:hospedaje_detail', pk=pk)
    else:
        form = ConsumoForm()

    productos = Product.objects.filter(active=True)
    return render(request, 'hotel/consumo_form.html', {
        'form': form, 'hospedaje': hospedaje, 'productos': productos
    })


@login_required
@module_required('hotel')
def hospedaje_pago_add(request, pk):
    hospedaje = get_object_or_404(Hospedaje, pk=pk)
    if request.method == 'POST':
        form = PagoHotelForm(request.POST)
        if form.is_valid():
            pago = form.save(commit=False)
            pago.hospedaje = hospedaje
            pago.registrado_por = request.user
            pago.save()
            messages.success(request, f'Pago de ${pago.monto} registrado exitosamente')
            return redirect('hotel:hospedaje_detail', pk=pk)
    else:
        form = PagoHotelForm()
    return render(request, 'hotel/pago_form.html', {
        'form': form, 'hospedaje': hospedaje
    })


@login_required
@module_required('hotel')
def hospedaje_checkout(request, pk):
    if request.method == 'POST':
        hospedaje = get_object_or_404(Hospedaje, pk=pk)

        # Finalizar hospedaje
        hospedaje.estado = 'finalizada'
        hospedaje.fecha_checkout = timezone.now()
        hospedaje.save()

        # Habitacion pasa a limpieza
        hospedaje.habitacion.estado = 'limpieza'
        hospedaje.habitacion.save()

        # Intentar crear factura via Factus si el usuario tiene modulo de facturacion
        try:
            profile = getattr(request.user, 'business_profile', None)
            has_invoicing = False
            if profile:
                has_invoicing = profile.has_invoicing
            if request.user.is_superuser:
                has_invoicing = True

            if has_invoicing and hospedaje.huesped.customer:
                from pos.models import Invoice, InvoiceItem
                from pos.factus_client import factus_client
                import uuid

                customer = hospedaje.huesped.customer
                reference_code = f"HOT-{uuid.uuid4().hex[:8].upper()}"

                total = hospedaje.precio_total + hospedaje.total_consumos
                invoice = Invoice.objects.create(
                    reference_code=reference_code,
                    customer=customer,
                    is_electronic=False,
                    status='local',
                    payment_form='1',
                    payment_method_code='10',
                    observation=f'Hospedaje {hospedaje.numero_hospedaje} - Hab. {hospedaje.habitacion.numero}',
                    subtotal=total,
                    tax_total=Decimal('0'),
                    discount_total=Decimal('0'),
                    total=total,
                )
                # Item por hospedaje
                InvoiceItem.objects.create(
                    invoice=invoice,
                    custom_name=f'Hospedaje Hab. {hospedaje.habitacion.numero} ({hospedaje.habitacion.tipo.nombre})',
                    quantity=1,
                    price=hospedaje.precio_total,
                    discount_rate=Decimal('0'),
                    tax_rate='0.00',
                    subtotal=hospedaje.precio_total,
                )
                # Items por consumos
                for consumo in hospedaje.consumos.all():
                    InvoiceItem.objects.create(
                        invoice=invoice,
                        product=consumo.producto,
                        quantity=consumo.cantidad,
                        price=consumo.precio_unitario,
                        discount_rate=Decimal('0'),
                        tax_rate=consumo.producto.tax_rate,
                        subtotal=consumo.subtotal,
                    )
                messages.info(request, f'Factura local {reference_code} generada para el hospedaje.')
        except Exception:
            pass  # No interrumpir checkout si falla la facturacion

        messages.success(
            request,
            f'Check-out realizado para hospedaje {hospedaje.numero_hospedaje}.'
        )
        return redirect('hotel:hospedaje_detail', pk=pk)
    return redirect('hotel:hospedaje_detail', pk=pk)
