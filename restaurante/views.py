import json
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.utils import timezone
from pos.decorators import module_required
from .models import (
    Mesa, CategoriaMenu, ItemMenu, Orden, DetalleOrden, ReservaRestaurante
)
from .forms import (
    MesaForm, CategoriaMenuForm, ItemMenuForm, OrdenForm,
    DetalleOrdenForm, ReservaRestauranteForm
)


# === DASHBOARD ===

@login_required
@module_required('restaurant')
def dashboard(request):
    today = timezone.now().date()
    mesas_disponibles = Mesa.objects.filter(activa=True, estado='disponible').count()
    mesas_ocupadas = Mesa.objects.filter(activa=True, estado='ocupada').count()
    mesas_reservadas = Mesa.objects.filter(activa=True, estado='reservada').count()
    total_mesas = Mesa.objects.filter(activa=True).count()

    ordenes_activas = Orden.objects.filter(
        estado__in=['abierta', 'preparando', 'servida']
    ).count()

    ventas_hoy = Orden.objects.filter(
        created_at__date=today, estado='cerrada'
    ).aggregate(total=Sum('total'))['total'] or Decimal('0')

    ordenes_hoy = Orden.objects.filter(created_at__date=today).count()

    ordenes_recientes = Orden.objects.all()[:10]
    mesas = Mesa.objects.filter(activa=True)

    reservas_hoy = ReservaRestaurante.objects.filter(
        fecha_hora__date=today,
        estado__in=['pendiente', 'confirmada']
    ).count()

    context = {
        'mesas_disponibles': mesas_disponibles,
        'mesas_ocupadas': mesas_ocupadas,
        'mesas_reservadas': mesas_reservadas,
        'total_mesas': total_mesas,
        'ordenes_activas': ordenes_activas,
        'ventas_hoy': ventas_hoy,
        'ordenes_hoy': ordenes_hoy,
        'ordenes_recientes': ordenes_recientes,
        'mesas': mesas,
        'reservas_hoy': reservas_hoy,
    }
    return render(request, 'restaurante/dashboard.html', context)


# === MESAS ===

@login_required
@module_required('restaurant')
def mesa_list(request):
    mesas = Mesa.objects.all()
    context = {'mesas': mesas}
    return render(request, 'restaurante/mesa_list.html', context)


@login_required
@module_required('restaurant')
def mesa_create(request):
    if request.method == 'POST':
        form = MesaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mesa creada exitosamente')
            return redirect('restaurante:mesa_list')
    else:
        form = MesaForm()
    return render(request, 'restaurante/mesa_form.html', {
        'form': form, 'title': 'Nueva Mesa'
    })


@login_required
@module_required('restaurant')
def mesa_edit(request, pk):
    mesa = get_object_or_404(Mesa, pk=pk)
    if request.method == 'POST':
        form = MesaForm(request.POST, instance=mesa)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mesa actualizada exitosamente')
            return redirect('restaurante:mesa_list')
    else:
        form = MesaForm(instance=mesa)
    return render(request, 'restaurante/mesa_form.html', {
        'form': form, 'title': f'Editar Mesa {mesa.numero}'
    })


# === CATEGORIAS DEL MENU ===

@login_required
@module_required('restaurant')
def categoria_menu_list(request):
    categorias = CategoriaMenu.objects.all()
    context = {'categorias': categorias}
    return render(request, 'restaurante/categoria_menu_list.html', context)


@login_required
@module_required('restaurant')
def categoria_menu_create(request):
    if request.method == 'POST':
        form = CategoriaMenuForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoria creada exitosamente')
            return redirect('restaurante:categoria_menu_list')
    else:
        form = CategoriaMenuForm()
    return render(request, 'restaurante/categoria_menu_form.html', {
        'form': form, 'title': 'Nueva Categoria'
    })


@login_required
@module_required('restaurant')
def categoria_menu_edit(request, pk):
    categoria = get_object_or_404(CategoriaMenu, pk=pk)
    if request.method == 'POST':
        form = CategoriaMenuForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoria actualizada exitosamente')
            return redirect('restaurante:categoria_menu_list')
    else:
        form = CategoriaMenuForm(instance=categoria)
    return render(request, 'restaurante/categoria_menu_form.html', {
        'form': form, 'title': f'Editar Categoria: {categoria.nombre}'
    })


# === MENU ===

@login_required
@module_required('restaurant')
def menu_list(request):
    categorias = CategoriaMenu.objects.filter(activa=True).prefetch_related('items')
    items_sin_categoria = ItemMenu.objects.filter(categoria__isnull=True)
    context = {
        'categorias': categorias,
        'items_sin_categoria': items_sin_categoria,
    }
    return render(request, 'restaurante/menu_list.html', context)


@login_required
@module_required('restaurant')
def item_menu_create(request):
    if request.method == 'POST':
        form = ItemMenuForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Item de menu creado exitosamente')
            return redirect('restaurante:menu_list')
    else:
        form = ItemMenuForm()
    return render(request, 'restaurante/item_menu_form.html', {
        'form': form, 'title': 'Nuevo Item de Menu'
    })


@login_required
@module_required('restaurant')
def item_menu_edit(request, pk):
    item = get_object_or_404(ItemMenu, pk=pk)
    if request.method == 'POST':
        form = ItemMenuForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Item de menu actualizado exitosamente')
            return redirect('restaurante:menu_list')
    else:
        form = ItemMenuForm(instance=item)
    return render(request, 'restaurante/item_menu_form.html', {
        'form': form, 'title': f'Editar: {item.nombre}'
    })


# === ORDENES ===

@login_required
@module_required('restaurant')
def orden_list(request):
    ordenes = Orden.objects.select_related('mesa', 'mesero', 'cliente').all()
    estado = request.GET.get('estado', '')
    if estado:
        ordenes = ordenes.filter(estado=estado)
    context = {
        'ordenes': ordenes,
        'estado_filter': estado,
        'estados': Orden.ESTADO_CHOICES,
    }
    return render(request, 'restaurante/orden_list.html', context)


@login_required
@module_required('restaurant')
def orden_create(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            mesa_id = data.get('mesa_id')
            items = data.get('items', [])

            if not items:
                return JsonResponse({'error': 'Debe agregar al menos un item'}, status=400)

            mesa = None
            if mesa_id:
                mesa = Mesa.objects.get(pk=mesa_id)

            numero = Orden.generate_numero()
            orden = Orden.objects.create(
                numero_orden=numero,
                mesa=mesa,
                mesero=request.user,
                estado='abierta',
                observaciones=data.get('observaciones', ''),
            )

            for item_data in items:
                item_menu = ItemMenu.objects.get(pk=item_data['item_menu_id'])
                cantidad = int(item_data.get('cantidad', 1))
                notas = item_data.get('notas', '')
                DetalleOrden.objects.create(
                    orden=orden,
                    item_menu=item_menu,
                    cantidad=cantidad,
                    precio_unitario=item_menu.precio,
                    subtotal=item_menu.precio * cantidad,
                    notas=notas,
                )

            orden.calcular_totales()

            if mesa:
                mesa.estado = 'ocupada'
                mesa.save(update_fields=['estado'])

            return JsonResponse({
                'success': True,
                'orden_id': orden.id,
                'numero_orden': orden.numero_orden,
                'total': str(orden.total),
                'message': f'Orden {orden.numero_orden} creada exitosamente',
            })

        except ItemMenu.DoesNotExist:
            return JsonResponse({'error': 'Item de menu no encontrado'}, status=404)
        except Mesa.DoesNotExist:
            return JsonResponse({'error': 'Mesa no encontrada'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    # GET: mostrar formulario
    mesas = Mesa.objects.filter(activa=True, estado='disponible')
    categorias = CategoriaMenu.objects.filter(activa=True).prefetch_related('items')
    items_disponibles = ItemMenu.objects.filter(disponible=True).select_related('categoria')
    from pos.models import Customer
    clientes = Customer.objects.all()

    context = {
        'mesas': mesas,
        'categorias': categorias,
        'items_disponibles': items_disponibles,
        'clientes': clientes,
    }
    return render(request, 'restaurante/orden_form.html', context)


@login_required
@module_required('restaurant')
def orden_detail(request, pk):
    orden = get_object_or_404(
        Orden.objects.select_related('mesa', 'mesero', 'cliente'),
        pk=pk
    )
    detalles = orden.detalles.select_related('item_menu').all()
    items_menu = ItemMenu.objects.filter(disponible=True).select_related('categoria')
    context = {
        'orden': orden,
        'detalles': detalles,
        'items_menu': items_menu,
    }
    return render(request, 'restaurante/orden_detail.html', context)


@login_required
@module_required('restaurant')
def orden_agregar_item(request, pk):
    if request.method != 'POST':
        return JsonResponse({'error': 'Metodo no permitido'}, status=405)

    orden = get_object_or_404(Orden, pk=pk)
    if orden.estado in ('cerrada', 'cancelada'):
        return JsonResponse({'error': 'No se pueden agregar items a una orden cerrada o cancelada'}, status=400)

    try:
        data = json.loads(request.body)
        item_menu = ItemMenu.objects.get(pk=data['item_menu_id'])
        cantidad = int(data.get('cantidad', 1))
        notas = data.get('notas', '')

        detalle = DetalleOrden.objects.create(
            orden=orden,
            item_menu=item_menu,
            cantidad=cantidad,
            precio_unitario=item_menu.precio,
            subtotal=item_menu.precio * cantidad,
            notas=notas,
        )
        orden.calcular_totales()

        return JsonResponse({
            'success': True,
            'detalle_id': detalle.id,
            'total': str(orden.total),
            'message': f'{item_menu.nombre} agregado a la orden',
        })
    except ItemMenu.DoesNotExist:
        return JsonResponse({'error': 'Item de menu no encontrado'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@module_required('restaurant')
def orden_cerrar(request, pk):
    orden = get_object_or_404(
        Orden.objects.select_related('mesa', 'mesero', 'cliente'),
        pk=pk
    )
    detalles = orden.detalles.select_related('item_menu').all()

    if request.method == 'POST':
        propina = request.POST.get('propina', '0')
        try:
            orden.propina = Decimal(propina)
        except Exception:
            orden.propina = Decimal('0')

        orden.estado = 'cerrada'
        orden.calcular_totales()

        if orden.mesa:
            orden.mesa.estado = 'disponible'
            orden.mesa.save(update_fields=['estado'])

        messages.success(request, f'Orden {orden.numero_orden} cerrada exitosamente. Total: ${orden.total}')
        return redirect('restaurante:orden_list')

    context = {
        'orden': orden,
        'detalles': detalles,
    }
    return render(request, 'restaurante/orden_cerrar.html', context)


# === COCINA ===

@login_required
@module_required('restaurant')
def cocina_view(request):
    detalles_pendientes = DetalleOrden.objects.filter(
        estado__in=['pendiente', 'preparando'],
        orden__estado__in=['abierta', 'preparando']
    ).select_related('orden', 'orden__mesa', 'item_menu').order_by('orden__created_at')

    # Agrupar por orden
    ordenes_dict = {}
    for detalle in detalles_pendientes:
        orden_id = detalle.orden.id
        if orden_id not in ordenes_dict:
            ordenes_dict[orden_id] = {
                'orden': detalle.orden,
                'detalles': [],
            }
        ordenes_dict[orden_id]['detalles'].append(detalle)

    context = {
        'ordenes_cocina': ordenes_dict.values(),
    }
    return render(request, 'restaurante/cocina.html', context)


@login_required
@module_required('restaurant')
def cocina_actualizar_item(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Metodo no permitido'}, status=405)

    try:
        data = json.loads(request.body)
        detalle_id = data.get('detalle_id')
        nuevo_estado = data.get('estado')

        if nuevo_estado not in ['pendiente', 'preparando', 'listo', 'entregado', 'cancelado']:
            return JsonResponse({'error': 'Estado no valido'}, status=400)

        detalle = DetalleOrden.objects.select_related('orden').get(pk=detalle_id)
        detalle.estado = nuevo_estado
        detalle.save(update_fields=['estado'])

        # Si todos los detalles estan listos o entregados, actualizar estado de la orden
        orden = detalle.orden
        detalles_orden = orden.detalles.exclude(estado='cancelado')
        todos_listos = all(d.estado in ('listo', 'entregado') for d in detalles_orden)
        alguno_preparando = any(d.estado == 'preparando' for d in detalles_orden)

        if todos_listos:
            orden.estado = 'servida'
            orden.save(update_fields=['estado'])
        elif alguno_preparando or any(d.estado == 'listo' for d in detalles_orden):
            orden.estado = 'preparando'
            orden.save(update_fields=['estado'])

        return JsonResponse({
            'success': True,
            'message': f'Item actualizado a {nuevo_estado}',
            'orden_estado': orden.estado,
        })
    except DetalleOrden.DoesNotExist:
        return JsonResponse({'error': 'Detalle no encontrado'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# === RESERVAS ===

@login_required
@module_required('restaurant')
def reserva_list(request):
    reservas = ReservaRestaurante.objects.select_related('mesa').all()
    estado = request.GET.get('estado', '')
    if estado:
        reservas = reservas.filter(estado=estado)
    context = {
        'reservas': reservas,
        'estado_filter': estado,
        'estados': ReservaRestaurante.ESTADO_CHOICES,
    }
    return render(request, 'restaurante/reserva_list.html', context)


@login_required
@module_required('restaurant')
def reserva_create(request):
    if request.method == 'POST':
        form = ReservaRestauranteForm(request.POST)
        if form.is_valid():
            reserva = form.save()
            if reserva.mesa and reserva.estado == 'confirmada':
                reserva.mesa.estado = 'reservada'
                reserva.mesa.save(update_fields=['estado'])
            messages.success(request, 'Reserva creada exitosamente')
            return redirect('restaurante:reserva_list')
    else:
        form = ReservaRestauranteForm()
    return render(request, 'restaurante/reserva_form.html', {
        'form': form, 'title': 'Nueva Reserva'
    })


@login_required
@module_required('restaurant')
def reserva_edit(request, pk):
    reserva = get_object_or_404(ReservaRestaurante, pk=pk)
    if request.method == 'POST':
        form = ReservaRestauranteForm(request.POST, instance=reserva)
        if form.is_valid():
            reserva = form.save()
            if reserva.mesa:
                if reserva.estado == 'confirmada':
                    reserva.mesa.estado = 'reservada'
                elif reserva.estado in ('cancelada', 'completada'):
                    reserva.mesa.estado = 'disponible'
                reserva.mesa.save(update_fields=['estado'])
            messages.success(request, 'Reserva actualizada exitosamente')
            return redirect('restaurante:reserva_list')
    else:
        form = ReservaRestauranteForm(instance=reserva)
    return render(request, 'restaurante/reserva_form.html', {
        'form': form, 'title': f'Editar Reserva: {reserva.nombre_cliente}'
    })
