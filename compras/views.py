import json
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.utils import timezone
from pos.decorators import module_required
from pos.models import Supplier, Product, Warehouse, ProductStock, StockMovement
from .models import OrdenCompra, DetalleOrdenCompra, RecepcionCompra, DetalleRecepcion
from .forms import OrdenCompraForm, RecepcionCompraForm


# === DASHBOARD ===

@login_required
@module_required('purchases')
def dashboard(request):
    today = timezone.now().date()
    month_start = today.replace(day=1)

    ordenes_pendientes = OrdenCompra.objects.filter(
        estado__in=['borrador', 'enviada', 'parcial']
    ).count()

    recepciones_mes = RecepcionCompra.objects.filter(
        fecha__gte=month_start, fecha__lte=today
    ).count()

    total_compras_mes = OrdenCompra.objects.filter(
        fecha__gte=month_start, fecha__lte=today
    ).exclude(estado='cancelada').aggregate(
        total=Sum('total')
    )['total'] or 0

    ordenes_recientes = OrdenCompra.objects.select_related('proveedor').all()[:10]

    context = {
        'ordenes_pendientes': ordenes_pendientes,
        'recepciones_mes': recepciones_mes,
        'total_compras_mes': total_compras_mes,
        'ordenes_recientes': ordenes_recientes,
    }
    return render(request, 'compras/dashboard.html', context)


# === ORDENES DE COMPRA ===

@login_required
@module_required('purchases')
def orden_list(request):
    ordenes = OrdenCompra.objects.select_related('proveedor').all()

    estado_filter = request.GET.get('estado', '')
    if estado_filter:
        ordenes = ordenes.filter(estado=estado_filter)

    context = {
        'ordenes': ordenes,
        'estado_filter': estado_filter,
        'estado_choices': OrdenCompra.ESTADO_CHOICES,
    }
    return render(request, 'compras/orden_list.html', context)


@login_required
@module_required('purchases')
def orden_create(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'error': 'JSON invalido'}, status=400)

        header = data.get('header', {})
        items = data.get('items', [])

        if not items:
            return JsonResponse({'success': False, 'error': 'Debe agregar al menos un producto'}, status=400)

        proveedor_id = header.get('proveedor')
        fecha = header.get('fecha')

        if not proveedor_id or not fecha:
            return JsonResponse({'success': False, 'error': 'Proveedor y fecha son obligatorios'}, status=400)

        try:
            proveedor = Supplier.objects.get(pk=proveedor_id)
        except Supplier.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Proveedor no encontrado'}, status=400)

        orden = OrdenCompra(
            numero=OrdenCompra.generate_numero(),
            proveedor=proveedor,
            fecha=fecha,
            fecha_entrega_esperada=header.get('fecha_entrega_esperada') or None,
            observaciones=header.get('observaciones', ''),
            created_by=request.user,
        )
        orden.save()

        for item in items:
            producto_id = item.get('producto')
            cantidad = item.get('cantidad')
            precio_unitario = item.get('precio_unitario')
            impuesto_porcentaje = item.get('impuesto_porcentaje', 19)

            if not producto_id or not cantidad or not precio_unitario:
                continue

            try:
                producto = Product.objects.get(pk=producto_id)
            except Product.DoesNotExist:
                continue

            DetalleOrdenCompra.objects.create(
                orden=orden,
                producto=producto,
                cantidad=Decimal(str(cantidad)),
                precio_unitario=Decimal(str(precio_unitario)),
                impuesto_porcentaje=Decimal(str(impuesto_porcentaje)),
            )

        orden.calcular_totales()

        return JsonResponse({
            'success': True,
            'redirect': f'/compras/ordenes/{orden.pk}/'
        })

    # GET - mostrar formulario
    form = OrdenCompraForm()
    proveedores = Supplier.objects.filter(active=True)
    productos = Product.objects.filter(active=True)

    context = {
        'form': form,
        'proveedores': proveedores,
        'productos': productos,
    }
    return render(request, 'compras/orden_form.html', context)


@login_required
@module_required('purchases')
def orden_detail(request, pk):
    orden = get_object_or_404(
        OrdenCompra.objects.select_related('proveedor', 'created_by'),
        pk=pk
    )
    detalles = orden.detalles.select_related('producto').all()
    recepciones = orden.recepciones.select_related('bodega', 'created_by').all()

    context = {
        'orden': orden,
        'detalles': detalles,
        'recepciones': recepciones,
    }
    return render(request, 'compras/orden_detail.html', context)


@login_required
@module_required('purchases')
def orden_enviar(request, pk):
    if request.method == 'POST':
        orden = get_object_or_404(OrdenCompra, pk=pk)
        if orden.estado == 'borrador':
            orden.estado = 'enviada'
            orden.save(update_fields=['estado'])
            messages.success(request, f'Orden {orden.numero} marcada como enviada.')
        else:
            messages.warning(request, 'Solo se pueden enviar ordenes en estado borrador.')
    return redirect('compras:orden_detail', pk=pk)


@login_required
@module_required('purchases')
def orden_cancelar(request, pk):
    if request.method == 'POST':
        orden = get_object_or_404(OrdenCompra, pk=pk)
        if orden.estado in ('borrador', 'enviada'):
            orden.estado = 'cancelada'
            orden.save(update_fields=['estado'])
            messages.success(request, f'Orden {orden.numero} cancelada.')
        else:
            messages.warning(request, 'No se puede cancelar una orden con recepciones.')
    return redirect('compras:orden_detail', pk=pk)


# === RECEPCIONES ===

@login_required
@module_required('purchases')
def recepcion_create(request, orden_pk):
    orden = get_object_or_404(
        OrdenCompra.objects.select_related('proveedor'),
        pk=orden_pk
    )

    if orden.estado in ('cancelada', 'recibida'):
        messages.warning(request, 'No se pueden crear recepciones para esta orden.')
        return redirect('compras:orden_detail', pk=orden.pk)

    detalles_pendientes = []
    for detalle in orden.detalles.select_related('producto').all():
        pendiente = detalle.pendiente_recibir
        if pendiente > 0:
            detalles_pendientes.append({
                'detalle': detalle,
                'pendiente': pendiente,
            })

    if not detalles_pendientes:
        messages.info(request, 'No hay items pendientes por recibir.')
        return redirect('compras:orden_detail', pk=orden.pk)

    if request.method == 'POST':
        form = RecepcionCompraForm(request.POST)
        if form.is_valid():
            recepcion = form.save(commit=False)
            recepcion.orden = orden
            recepcion.fecha = timezone.now().date()
            recepcion.created_by = request.user
            recepcion.save()

            hay_items = False
            for detalle_info in detalles_pendientes:
                detalle = detalle_info['detalle']
                field_name = f'cantidad_{detalle.pk}'
                cantidad_str = request.POST.get(field_name, '0')

                try:
                    cantidad = Decimal(cantidad_str)
                except Exception:
                    cantidad = Decimal('0')

                if cantidad <= 0:
                    continue

                # No recibir mas de lo pendiente
                pendiente = detalle.pendiente_recibir
                if cantidad > pendiente:
                    cantidad = pendiente

                hay_items = True

                # Crear detalle de recepcion
                DetalleRecepcion.objects.create(
                    recepcion=recepcion,
                    detalle_orden=detalle,
                    producto=detalle.producto,
                    cantidad_recibida=cantidad,
                )

                # Actualizar cantidad recibida en el detalle de la orden
                detalle.cantidad_recibida += cantidad
                detalle.save(update_fields=['cantidad_recibida'])

                # Crear movimiento de inventario
                StockMovement.objects.create(
                    product=detalle.producto,
                    warehouse=recepcion.bodega,
                    movement_type='in',
                    quantity=cantidad,
                    unit_cost=detalle.precio_unitario,
                    reference=f'OC-{orden.numero}',
                    notes=f'Recepcion de compra OC-{orden.numero}',
                    created_by=request.user,
                )

                # Actualizar stock del producto
                detalle.producto.stock_quantity += cantidad
                detalle.producto.save(update_fields=['stock_quantity'])

                # Actualizar stock por bodega
                product_stock, created = ProductStock.objects.get_or_create(
                    product=detalle.producto,
                    warehouse=recepcion.bodega,
                    defaults={'quantity': Decimal('0')}
                )
                product_stock.quantity += cantidad
                product_stock.save(update_fields=['quantity'])

            if not hay_items:
                recepcion.delete()
                messages.warning(request, 'Debe ingresar al menos una cantidad a recibir.')
                return redirect('compras:recepcion_create', orden_pk=orden.pk)

            # Verificar si todos los items fueron recibidos
            todos_recibidos = True
            for detalle in orden.detalles.all():
                if detalle.pendiente_recibir > 0:
                    todos_recibidos = False
                    break

            if todos_recibidos:
                orden.estado = 'recibida'
            else:
                orden.estado = 'parcial'
            orden.save(update_fields=['estado'])

            messages.success(request, 'Recepcion registrada exitosamente.')
            return redirect('compras:recepcion_detail', pk=recepcion.pk)
    else:
        form = RecepcionCompraForm()

    bodegas = Warehouse.objects.filter(active=True)

    context = {
        'orden': orden,
        'detalles_pendientes': detalles_pendientes,
        'form': form,
        'bodegas': bodegas,
    }
    return render(request, 'compras/recepcion_form.html', context)


@login_required
@module_required('purchases')
def recepcion_list(request):
    recepciones = RecepcionCompra.objects.select_related(
        'orden', 'orden__proveedor', 'bodega', 'created_by'
    ).all()

    context = {
        'recepciones': recepciones,
    }
    return render(request, 'compras/recepcion_list.html', context)


@login_required
@module_required('purchases')
def recepcion_detail(request, pk):
    recepcion = get_object_or_404(
        RecepcionCompra.objects.select_related('orden', 'orden__proveedor', 'bodega', 'created_by'),
        pk=pk
    )
    detalles = recepcion.detalles.select_related('producto', 'detalle_orden').all()

    context = {
        'recepcion': recepcion,
        'detalles': detalles,
    }
    return render(request, 'compras/recepcion_detail.html', context)
