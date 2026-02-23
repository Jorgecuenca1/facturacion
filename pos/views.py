import json
import uuid
import base64
from decimal import Decimal
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q, F
from django.utils import timezone
from django.contrib.auth.models import User
from .models import (
    Customer, Product, Invoice, InvoiceItem, CreditNote,
    Category, Supplier, Warehouse, ProductStock, StockMovement,
    BusinessProfile, POSStation, POSSession, ModulePlan,
    Subscription, CustomerInteraction, ExpenseCategory, Expense,
    CompanyUser
)
from .forms import (
    LoginForm, CustomerForm, ProductForm, CategoryForm, SupplierForm,
    WarehouseForm, StockMovementForm, BusinessProfileForm, POSStationForm,
    CustomerInteractionForm, ExpenseCategoryForm, ExpenseForm,
    SubscriptionRequestForm, RegistrationForm,
    CompanyUserCreateForm, CompanyUserEditForm
)
from .factus_client import factus_client
from .decorators import module_required, company_owner_required


TRIAL_INVOICE_LIMIT = 5


def get_company_profile(user):
    """Obtiene el BusinessProfile de la empresa del usuario (owner o employee)."""
    if user.is_superuser:
        return getattr(user, 'business_profile', None)
    profile = getattr(user, 'business_profile', None)
    if profile:
        return profile
    cu = getattr(user, 'company_user', None)
    if cu and cu.is_active:
        return cu.company
    return None


def is_trial_invoicing(user):
    """Verifica si el usuario esta en modo trial de facturacion (sin suscripcion pagada)."""
    if user.is_superuser:
        return False
    profile = get_company_profile(user)
    if not profile:
        return True
    # Si tiene suscripcion activa de facturacion → no es trial
    return not Subscription.objects.filter(
        user=profile.user,
        module__code='invoicing',
        status='active'
    ).exists()


def get_company_invoice_count(user):
    """Cuenta facturas creadas por la empresa del usuario."""
    profile = get_company_profile(user)
    if not profile:
        return Invoice.objects.filter(created_by=user).count()
    # Contar facturas del owner + todos los empleados
    company_users = [profile.user.pk]
    company_users.extend(
        CompanyUser.objects.filter(company=profile).values_list('user_id', flat=True)
    )
    return Invoice.objects.filter(created_by__in=company_users).count()


def check_invoice_limit(user):
    """Retorna (puede_facturar, facturas_usadas, limite). Si no es trial, siempre True."""
    if not is_trial_invoicing(user):
        return True, 0, 0  # Sin limite
    count = get_company_invoice_count(user)
    return count < TRIAL_INVOICE_LIMIT, count, TRIAL_INVOICE_LIMIT


# === LANDING PAGE ===

def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'pos/landing.html')


# === AUTENTICACION ===

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
            else:
                messages.error(request, 'Usuario o contrasena incorrectos')
    else:
        form = LoginForm()
    return render(request, 'pos/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('landing')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            from django.contrib.auth.models import User
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password1'],
            )
            BusinessProfile.objects.create(
                user=user,
                business_name=form.cleaned_data['business_name'],
                business_type=form.cleaned_data['business_type'],
                nit=form.cleaned_data.get('nit', ''),
                phone=form.cleaned_data.get('phone', ''),
                email=form.cleaned_data['email'],
                has_invoicing=True,
            )
            login(request, user)
            messages.success(request, f'Bienvenido {user.username}! Tu cuenta ha sido creada. El modulo de Facturacion Electronica esta activo.')
            return redirect('dashboard')
    else:
        form = RegistrationForm()
    return render(request, 'pos/register.html', {'form': form})


# === DASHBOARD ===

@login_required
def dashboard(request):
    today = timezone.now().date()
    invoices_today = Invoice.objects.filter(created_at__date=today)
    total_today = invoices_today.aggregate(total=Sum('total'))['total'] or 0
    invoices_count_today = invoices_today.count()
    total_customers = Customer.objects.count()
    total_products = Product.objects.count()
    recent_invoices = Invoice.objects.all()[:10]

    # Stock bajo
    low_stock_products = Product.objects.filter(
        active=True, stock_quantity__lte=F('min_stock'), min_stock__gt=0
    )[:5]

    # Gastos del mes
    month_start = today.replace(day=1)
    expenses_month = Expense.objects.filter(date__gte=month_start, date__lte=today)
    total_expenses_month = expenses_month.aggregate(total=Sum('amount'))['total'] or 0

    # Ventas del mes
    invoices_month = Invoice.objects.filter(created_at__date__gte=month_start)
    total_sales_month = invoices_month.aggregate(total=Sum('total'))['total'] or 0

    # Trial info
    can_invoice, used, limit = check_invoice_limit(request.user)

    context = {
        'total_today': total_today,
        'invoices_count_today': invoices_count_today,
        'total_customers': total_customers,
        'total_products': total_products,
        'recent_invoices': recent_invoices,
        'low_stock_products': low_stock_products,
        'total_expenses_month': total_expenses_month,
        'total_sales_month': total_sales_month,
        'can_invoice': can_invoice,
        'trial_used': used,
        'trial_limit': limit,
        'is_trial': limit > 0,
    }
    return render(request, 'pos/dashboard.html', context)


# === POS (Punto de Venta) ===

@login_required
@module_required('pos')
def pos_view(request):
    products = Product.objects.filter(active=True)
    customers = Customer.objects.all()
    stations = POSStation.objects.filter(is_active=True)

    # Buscar sesion abierta del usuario
    open_session = POSSession.objects.filter(user=request.user, status='open').first()

    can_invoice, used, limit = check_invoice_limit(request.user)
    context = {
        'products': products,
        'customers': customers,
        'stations': stations,
        'open_session': open_session,
        'can_invoice': can_invoice,
        'trial_used': used,
        'trial_limit': limit,
        'is_trial': limit > 0,
    }
    return render(request, 'pos/pos.html', context)


@login_required
@module_required('pos')
def pos_create_invoice(request):
    """Crear factura desde el POS (AJAX)."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Metodo no permitido'}, status=405)

    # Verificar limite de facturas de prueba
    can_invoice, used, limit = check_invoice_limit(request.user)
    if not can_invoice:
        return JsonResponse({
            'error': f'Has alcanzado el limite de {limit} facturas de prueba. Contactanos o adquiere un plan para facturar sin limites.',
            'trial_limit': True,
            'used': used,
            'limit': limit,
        }, status=403)

    try:
        data = json.loads(request.body)
        customer_id = data.get('customer_id')
        cart_items = data.get('items', [])
        payment_form = data.get('payment_form', '1')
        payment_method_code = data.get('payment_method_code', '10')
        observation = data.get('observation', '')
        session_id = data.get('session_id')
        is_electronic = data.get('is_electronic', True)
        include_customer = data.get('include_customer', True)

        if not cart_items:
            return JsonResponse({'error': 'Debe agregar al menos un producto'}, status=400)

        # Si es electronica, siempre necesita cliente
        if is_electronic and not customer_id:
            return JsonResponse({'error': 'Para factura electronica debe seleccionar un cliente'}, status=400)

        # Obtener cliente si se proporciona
        customer = None
        if customer_id:
            customer = Customer.objects.get(id=customer_id)

        reference_code = Invoice.generate_reference_code()

        # Obtener sesion si existe
        pos_session = None
        pos_station = None
        if session_id:
            pos_session = POSSession.objects.filter(id=session_id, status='open').first()
            if pos_session:
                pos_station = pos_session.station

        # Construir items
        factus_items = []
        invoice_items_data = []
        total = Decimal('0')
        subtotal = Decimal('0')
        tax_total = Decimal('0')
        discount_total = Decimal('0')

        for item in cart_items:
            product = Product.objects.get(id=item['product_id'])
            quantity = int(item['quantity'])
            discount_rate = Decimal(str(item.get('discount_rate', 0)))

            item_total = product.price * quantity
            item_discount = item_total * discount_rate / 100
            item_after_discount = item_total - item_discount

            tax_rate_decimal = Decimal(product.tax_rate) / 100
            item_base = item_after_discount / (1 + tax_rate_decimal) if tax_rate_decimal > 0 else item_after_discount
            item_tax = item_after_discount - item_base

            subtotal += item_base
            tax_total += item_tax
            discount_total += item_discount
            total += item_after_discount

            if is_electronic:
                factus_items.append(product.to_factus_dict(quantity=quantity, discount_rate=float(discount_rate)))
            invoice_items_data.append({
                'product': product,
                'quantity': quantity,
                'price': product.price,
                'discount_rate': discount_rate,
                'tax_rate': product.tax_rate,
                'subtotal': item_after_discount,
            })

        factus_response = None
        factus_number = ''
        factus_id = None
        invoice_status = 'local'

        if is_electronic:
            # Construir payload para Factus
            factus_payload = {
                'numbering_range_id': 8,
                'reference_code': reference_code,
                'payment_form': payment_form,
                'payment_method_code': payment_method_code,
                'observation': observation,
                'customer': customer.to_factus_dict(),
                'items': factus_items,
            }

            # Enviar a Factus
            factus_response = factus_client.create_invoice(factus_payload)

            # Extraer numero de Factus
            resp_data = factus_response.get('data', {})
            bill_data = resp_data.get('bill', {}) if isinstance(resp_data, dict) else {}
            if bill_data:
                factus_number = bill_data.get('number', '')
                factus_id = bill_data.get('id')
            invoice_status = 'validated'

        # Guardar factura local
        invoice = Invoice.objects.create(
            reference_code=reference_code,
            customer=customer,
            is_electronic=is_electronic,
            factus_number=factus_number,
            factus_id=factus_id,
            status=invoice_status,
            payment_form=payment_form,
            payment_method_code=payment_method_code,
            observation=observation,
            subtotal=subtotal,
            tax_total=tax_total,
            discount_total=discount_total,
            total=total,
            factus_response=factus_response,
            pos_station=pos_station,
            pos_session=pos_session,
            created_by=request.user,
        )

        # Guardar items y descontar inventario
        for item_data in invoice_items_data:
            InvoiceItem.objects.create(invoice=invoice, **item_data)
            # Descontar stock
            product = item_data['product']
            product.stock_quantity = max(0, product.stock_quantity - item_data['quantity'])
            product.save(update_fields=['stock_quantity'])

            # Registrar movimiento de inventario
            default_warehouse = Warehouse.objects.filter(is_default=True).first()
            if pos_station:
                warehouse = pos_station.warehouse
            elif default_warehouse:
                warehouse = default_warehouse
            else:
                warehouse = Warehouse.objects.first()

            if warehouse:
                StockMovement.objects.create(
                    product=product,
                    warehouse=warehouse,
                    movement_type='sale',
                    quantity=item_data['quantity'],
                    unit_cost=product.cost_price,
                    reference=invoice.reference_code,
                    created_by=request.user,
                )
                # Actualizar stock por bodega
                ps, _ = ProductStock.objects.get_or_create(
                    product=product, warehouse=warehouse
                )
                ps.quantity = max(0, ps.quantity - item_data['quantity'])
                ps.save()

        # Actualizar sesion de caja
        if pos_session:
            pos_session.total_sales += total
            pos_session.invoices_count += 1
            if payment_method_code == '10':
                pos_session.total_cash_sales += total
            elif payment_method_code in ('48', '49'):
                pos_session.total_card_sales += total
            elif payment_method_code == '47':
                pos_session.total_transfer_sales += total
            pos_session.expected_cash = pos_session.opening_amount + pos_session.total_cash_sales
            pos_session.save()

        tipo = 'Factura electronica' if is_electronic else 'Factura'
        return JsonResponse({
            'success': True,
            'invoice_id': invoice.id,
            'factus_number': invoice.factus_number,
            'total': str(invoice.total),
            'message': f'{tipo} {invoice.factus_number or reference_code} creada exitosamente',
        })

    except Customer.DoesNotExist:
        return JsonResponse({'error': 'Cliente no encontrado'}, status=404)
    except Product.DoesNotExist:
        return JsonResponse({'error': 'Producto no encontrado'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# === SESIONES DE CAJA ===

@login_required
@module_required('pos')
def pos_session_open(request):
    if request.method == 'POST':
        station_id = request.POST.get('station_id')
        opening_amount = Decimal(request.POST.get('opening_amount', '0'))

        # Verificar que no tenga sesion abierta
        existing = POSSession.objects.filter(user=request.user, status='open').first()
        if existing:
            messages.warning(request, f'Ya tienes una sesion abierta en {existing.station.name}')
            return redirect('pos')

        station = get_object_or_404(POSStation, pk=station_id, is_active=True)
        POSSession.objects.create(
            station=station,
            user=request.user,
            opening_amount=opening_amount,
        )
        messages.success(request, f'Sesion de caja abierta en {station.name}')
        return redirect('pos')

    stations = POSStation.objects.filter(is_active=True)
    return render(request, 'pos/pos_session_open.html', {'stations': stations})


@login_required
@module_required('pos')
def pos_session_close(request, pk):
    session = get_object_or_404(POSSession, pk=pk, user=request.user, status='open')
    if request.method == 'POST':
        closing_amount = Decimal(request.POST.get('closing_amount', '0'))
        notes = request.POST.get('notes', '')
        session.closing_amount = closing_amount
        session.expected_cash = session.opening_amount + session.total_cash_sales
        session.difference = closing_amount - session.expected_cash
        session.closed_at = timezone.now()
        session.status = 'closed'
        session.notes = notes
        session.save()
        messages.success(request, f'Sesion cerrada. Diferencia: ${session.difference}')
        return redirect('pos_session_list')

    return render(request, 'pos/pos_session_close.html', {'session': session})


@login_required
@module_required('pos')
def pos_session_list(request):
    sessions = POSSession.objects.all()
    if not request.user.is_superuser:
        sessions = sessions.filter(user=request.user)
    return render(request, 'pos/pos_session_list.html', {'sessions': sessions})


# === FACTURAS ===

@login_required
@module_required('invoicing')
def invoice_list(request):
    invoices = Invoice.objects.all()
    search = request.GET.get('search', '')
    status = request.GET.get('status', '')
    if search:
        invoices = invoices.filter(
            Q(customer__names__icontains=search) |
            Q(factus_number__icontains=search) |
            Q(reference_code__icontains=search)
        )
    if status:
        invoices = invoices.filter(status=status)

    context = {'invoices': invoices, 'search': search, 'status': status}
    return render(request, 'pos/invoice_list.html', context)


@login_required
@module_required('invoicing')
def invoice_create_form(request):
    """Crear factura desde formulario independiente (sin POS). Items manuales."""
    if request.method == 'POST':
        # Verificar limite de facturas de prueba
        can_invoice, used, limit = check_invoice_limit(request.user)
        if not can_invoice:
            return JsonResponse({
                'error': f'Has alcanzado el limite de {limit} facturas de prueba. Contactanos o adquiere un plan para facturar sin limites.',
                'trial_limit': True,
                'used': used,
                'limit': limit,
            }, status=403)

        try:
            data = json.loads(request.body)
            customer_id = data.get('customer_id')
            cart_items = data.get('items', [])
            payment_form = data.get('payment_form', '1')
            payment_method_code = data.get('payment_method_code', '10')
            observation = data.get('observation', '')
            is_electronic = data.get('is_electronic', True)
            include_customer = data.get('include_customer', True)

            if not cart_items:
                return JsonResponse({'error': 'Debe agregar al menos un producto o servicio'}, status=400)

            if is_electronic and not customer_id:
                return JsonResponse({'error': 'Para factura electronica debe seleccionar un cliente'}, status=400)

            customer = None
            if customer_id:
                customer = Customer.objects.get(id=customer_id)

            reference_code = f"FAC-{uuid.uuid4().hex[:8].upper()}"

            # Construir items (todos son manuales/custom en este formulario)
            factus_items = []
            invoice_items_data = []
            total = Decimal('0')
            subtotal_val = Decimal('0')
            tax_total = Decimal('0')
            discount_total = Decimal('0')

            for item in cart_items:
                item_name = item.get('name', 'Servicio')
                item_price = Decimal(str(item.get('price', 0)))
                quantity = int(item.get('quantity', 1))
                discount_rate = Decimal(str(item.get('discount_rate', 0)))
                tax_rate = Decimal(str(item.get('tax_rate', 19)))

                # Precio ingresado es base (sin IVA).
                # Calcular igual que Factus: price_con_iva -> base = price/(1+rate) -> tax = price - base
                price_with_tax = (item_price * (1 + tax_rate / 100)).quantize(Decimal('0.01'))
                line_with_tax = price_with_tax * quantity
                item_discount = (line_with_tax * discount_rate / 100).quantize(Decimal('0.01'))
                after_discount = line_with_tax - item_discount

                tax_rate_decimal = tax_rate / 100
                if tax_rate_decimal > 0:
                    item_base = (after_discount / (1 + tax_rate_decimal)).quantize(Decimal('0.01'))
                else:
                    item_base = after_discount
                item_tax = after_discount - item_base

                subtotal_val += item_base
                tax_total += item_tax
                discount_total += item_discount
                total += after_discount

                if is_electronic:
                    tribute_id = 1  # IVA por defecto
                    factus_items.append({
                        'code_reference': f"SRV-{uuid.uuid4().hex[:6].upper()}",
                        'name': item_name,
                        'quantity': quantity,
                        'price': float(price_with_tax),
                        'tax_rate': f"{tax_rate:.2f}",
                        'discount_rate': float(discount_rate),
                        'unit_measure_id': 70,
                        'standard_code_id': 1,
                        'is_excluded': 0,
                        'tribute_id': tribute_id,
                        'withholding_taxes': [],
                    })

                invoice_items_data.append({
                    'custom_name': item_name,
                    'quantity': quantity,
                    'price': item_price,
                    'discount_rate': discount_rate,
                    'tax_rate': str(tax_rate),
                    'subtotal': after_discount,
                })

            factus_response = None
            factus_number = ''
            factus_id = None
            invoice_status = 'local'

            if is_electronic:
                factus_payload = {
                    'numbering_range_id': 8,
                    'reference_code': reference_code,
                    'payment_form': payment_form,
                    'payment_method_code': payment_method_code,
                    'observation': observation,
                    'customer': customer.to_factus_dict(),
                    'items': factus_items,
                }
                factus_response = factus_client.create_invoice(factus_payload)
                resp_data = factus_response.get('data', {})
                bill_data = resp_data.get('bill', {}) if isinstance(resp_data, dict) else {}
                if bill_data:
                    factus_number = bill_data.get('number', '')
                    factus_id = bill_data.get('id')
                invoice_status = 'validated'

            invoice = Invoice.objects.create(
                reference_code=reference_code,
                customer=customer,
                is_electronic=is_electronic,
                factus_number=factus_number,
                factus_id=factus_id,
                status=invoice_status,
                payment_form=payment_form,
                payment_method_code=payment_method_code,
                observation=observation,
                subtotal=subtotal_val,
                tax_total=tax_total,
                discount_total=discount_total,
                total=total,
                factus_response=factus_response,
                created_by=request.user,
            )

            # Guardar items (sin descontar inventario, son items manuales)
            for item_data in invoice_items_data:
                InvoiceItem.objects.create(invoice=invoice, **item_data)

            tipo = 'Factura electronica' if is_electronic else 'Factura'
            return JsonResponse({
                'success': True,
                'invoice_id': invoice.id,
                'factus_number': invoice.factus_number,
                'total': str(invoice.total),
                'message': f'{tipo} {invoice.factus_number or reference_code} creada exitosamente',
            })

        except Customer.DoesNotExist:
            return JsonResponse({'error': 'Cliente no encontrado'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    # GET: mostrar formulario
    customers = Customer.objects.all()
    can_invoice, used, limit = check_invoice_limit(request.user)
    context = {
        'customers': customers,
        'can_invoice': can_invoice,
        'trial_used': used,
        'trial_limit': limit,
        'is_trial': limit > 0,
    }
    return render(request, 'pos/invoice_create.html', context)


@login_required
@module_required('invoicing')
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    items = invoice.items.all()
    context = {'invoice': invoice, 'items': items}
    return render(request, 'pos/invoice_detail.html', context)


@login_required
def invoice_print(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    factus_data = invoice.factus_response or {}
    data = factus_data.get('data', {})
    context = {
        'invoice': invoice,
        'data': data,
        'bill': data.get('bill', {}),
        'company': data.get('company', {}),
        'customer': data.get('customer', {}),
        'establishment': data.get('establishment', {}),
        'items': data.get('items', []),
        'numbering_range': data.get('numbering_range', {}),
        'withholding_taxes': data.get('withholding_taxes', []),
        'allowance_charges': data.get('allowance_charges', []),
        'credit_notes': data.get('credit_notes', []),
        'debit_notes': data.get('debit_notes', []),
    }
    return render(request, 'pos/invoice_print.html', context)


@login_required
def invoice_download_pdf(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    if not invoice.factus_number:
        messages.error(request, 'Esta factura no tiene numero de Factus')
        return redirect('invoice_detail', pk=pk)
    try:
        response = factus_client.download_invoice_pdf(invoice.factus_number)
        resp_data = response.json()
        pdf_base64 = resp_data.get('data', {}).get('pdf_base_64_encoded', '')
        if pdf_base64:
            pdf_bytes = base64.b64decode(pdf_base64)
            http_response = HttpResponse(pdf_bytes, content_type='application/pdf')
            http_response['Content-Disposition'] = f'inline; filename="factura_{invoice.factus_number}.pdf"'
            return http_response
        messages.error(request, 'No se pudo obtener el PDF')
    except Exception as e:
        messages.error(request, f'Error al descargar PDF: {str(e)}')
    return redirect('invoice_detail', pk=pk)


@login_required
def invoice_download_xml(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    if not invoice.factus_number:
        messages.error(request, 'Esta factura no tiene numero de Factus')
        return redirect('invoice_detail', pk=pk)
    try:
        response = factus_client.download_invoice_xml(invoice.factus_number)
        resp_data = response.json()
        xml_base64 = resp_data.get('data', {}).get('xml_base_64_encoded', '')
        file_name = resp_data.get('data', {}).get('file_name', invoice.factus_number)
        if xml_base64:
            xml_bytes = base64.b64decode(xml_base64)
            http_response = HttpResponse(xml_bytes, content_type='application/xml')
            http_response['Content-Disposition'] = f'attachment; filename="{file_name}.xml"'
            return http_response
        messages.error(request, 'No se pudo obtener el XML')
    except Exception as e:
        messages.error(request, f'Error al descargar XML: {str(e)}')
    return redirect('invoice_detail', pk=pk)


@login_required
def invoice_send_email(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    if not invoice.factus_number:
        messages.error(request, 'Esta factura no tiene numero de Factus')
        return redirect('invoice_detail', pk=pk)
    try:
        factus_client.send_invoice_email(invoice.factus_number)
        messages.success(request, 'Correo enviado exitosamente')
    except Exception as e:
        messages.error(request, f'Error al enviar correo: {str(e)}')
    return redirect('invoice_detail', pk=pk)


# === CLIENTES ===

@login_required
def customer_list(request):
    customers = Customer.objects.all()
    search = request.GET.get('search', '')
    if search:
        customers = customers.filter(
            Q(names__icontains=search) | Q(identification__icontains=search)
        )
    context = {'customers': customers, 'search': search}
    return render(request, 'pos/customer_list.html', context)


@login_required
def customer_create(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente creado exitosamente')
            return redirect('customer_list')
    else:
        form = CustomerForm()
    return render(request, 'pos/customer_form.html', {'form': form, 'title': 'Nuevo Cliente'})


@login_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado exitosamente')
            return redirect('customer_list')
    else:
        form = CustomerForm(instance=customer)
    return render(request, 'pos/customer_form.html', {'form': form, 'title': 'Editar Cliente'})


@login_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        try:
            customer.delete()
            messages.success(request, 'Cliente eliminado')
        except Exception:
            messages.error(request, 'No se puede eliminar: el cliente tiene facturas asociadas')
    return redirect('customer_list')


@login_required
@module_required('customer_tracking')
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    interactions = customer.interactions.all()[:20]
    invoices = Invoice.objects.filter(customer=customer)[:20]
    total_purchases = invoices.aggregate(total=Sum('total'))['total'] or 0
    purchase_count = invoices.count()

    # Seguimientos pendientes
    today = timezone.now().date()
    pending_followups = customer.interactions.filter(
        next_followup__lte=today, next_followup__isnull=False
    )

    context = {
        'customer': customer,
        'interactions': interactions,
        'invoices': invoices,
        'total_purchases': total_purchases,
        'purchase_count': purchase_count,
        'pending_followups': pending_followups,
    }
    return render(request, 'pos/customer_detail.html', context)


@login_required
@module_required('customer_tracking')
def customer_interaction_create(request, customer_pk):
    customer = get_object_or_404(Customer, pk=customer_pk)
    if request.method == 'POST':
        form = CustomerInteractionForm(request.POST)
        if form.is_valid():
            interaction = form.save(commit=False)
            interaction.customer = customer
            interaction.created_by = request.user
            interaction.save()
            messages.success(request, 'Interaccion registrada')
            return redirect('customer_detail', pk=customer_pk)
    else:
        form = CustomerInteractionForm()
    return render(request, 'pos/interaction_form.html', {
        'form': form, 'customer': customer
    })


# === PRODUCTOS ===

@login_required
def product_list(request):
    products = Product.objects.all()
    search = request.GET.get('search', '')
    category_id = request.GET.get('category', '')
    stock_filter = request.GET.get('stock', '')

    if search:
        products = products.filter(
            Q(name__icontains=search) | Q(code_reference__icontains=search) | Q(barcode__icontains=search)
        )
    if category_id:
        products = products.filter(category_id=category_id)
    if stock_filter == 'low':
        products = products.filter(stock_quantity__lte=F('min_stock'), min_stock__gt=0)
    elif stock_filter == 'out':
        products = products.filter(stock_quantity__lte=0)

    categories = Category.objects.filter(active=True)
    context = {
        'products': products, 'search': search,
        'categories': categories, 'selected_category': category_id,
        'stock_filter': stock_filter,
    }
    return render(request, 'pos/product_list.html', context)


@login_required
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado exitosamente')
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'pos/product_form.html', {'form': form, 'title': 'Nuevo Producto'})


@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado exitosamente')
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'pos/product_form.html', {'form': form, 'title': 'Editar Producto'})


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        try:
            product.delete()
            messages.success(request, 'Producto eliminado')
        except Exception:
            messages.error(request, 'No se puede eliminar: el producto tiene facturas asociadas')
    return redirect('product_list')


# === CATEGORIAS ===

@login_required
@module_required('inventory')
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'pos/category_list.html', {'categories': categories})


@login_required
@module_required('inventory')
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoria creada')
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'pos/category_form.html', {'form': form, 'title': 'Nueva Categoria'})


@login_required
@module_required('inventory')
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoria actualizada')
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'pos/category_form.html', {'form': form, 'title': 'Editar Categoria'})


@login_required
@module_required('inventory')
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        try:
            category.delete()
            messages.success(request, 'Categoria eliminada')
        except Exception:
            messages.error(request, 'No se puede eliminar: tiene productos asociados')
    return redirect('category_list')


# === PROVEEDORES ===

@login_required
@module_required('inventory')
def supplier_list(request):
    suppliers = Supplier.objects.all()
    search = request.GET.get('search', '')
    if search:
        suppliers = suppliers.filter(
            Q(name__icontains=search) | Q(nit__icontains=search)
        )
    return render(request, 'pos/supplier_list.html', {'suppliers': suppliers, 'search': search})


@login_required
@module_required('inventory')
def supplier_create(request):
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor creado')
            return redirect('supplier_list')
    else:
        form = SupplierForm()
    return render(request, 'pos/supplier_form.html', {'form': form, 'title': 'Nuevo Proveedor'})


@login_required
@module_required('inventory')
def supplier_edit(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor actualizado')
            return redirect('supplier_list')
    else:
        form = SupplierForm(instance=supplier)
    return render(request, 'pos/supplier_form.html', {'form': form, 'title': 'Editar Proveedor'})


@login_required
@module_required('inventory')
def supplier_delete(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        try:
            supplier.delete()
            messages.success(request, 'Proveedor eliminado')
        except Exception:
            messages.error(request, 'No se puede eliminar: tiene productos asociados')
    return redirect('supplier_list')


# === BODEGAS ===

@login_required
@module_required('inventory')
def warehouse_list(request):
    warehouses = Warehouse.objects.all()
    return render(request, 'pos/warehouse_list.html', {'warehouses': warehouses})


@login_required
@module_required('inventory')
def warehouse_create(request):
    if request.method == 'POST':
        form = WarehouseForm(request.POST)
        if form.is_valid():
            wh = form.save()
            if wh.is_default:
                Warehouse.objects.exclude(pk=wh.pk).update(is_default=False)
            messages.success(request, 'Bodega creada')
            return redirect('warehouse_list')
    else:
        form = WarehouseForm()
    return render(request, 'pos/warehouse_form.html', {'form': form, 'title': 'Nueva Bodega'})


@login_required
@module_required('inventory')
def warehouse_edit(request, pk):
    warehouse = get_object_or_404(Warehouse, pk=pk)
    if request.method == 'POST':
        form = WarehouseForm(request.POST, instance=warehouse)
        if form.is_valid():
            wh = form.save()
            if wh.is_default:
                Warehouse.objects.exclude(pk=wh.pk).update(is_default=False)
            messages.success(request, 'Bodega actualizada')
            return redirect('warehouse_list')
    else:
        form = WarehouseForm(instance=warehouse)
    return render(request, 'pos/warehouse_form.html', {'form': form, 'title': 'Editar Bodega'})


# === INVENTARIO ===

@login_required
@module_required('inventory')
def inventory_dashboard(request):
    total_products = Product.objects.filter(active=True).count()
    low_stock = Product.objects.filter(
        active=True, stock_quantity__lte=F('min_stock'), min_stock__gt=0
    )
    out_of_stock = Product.objects.filter(active=True, stock_quantity__lte=0)
    total_value = Product.objects.filter(active=True).aggregate(
        total=Sum(F('stock_quantity') * F('cost_price'))
    )['total'] or 0
    total_sale_value = Product.objects.filter(active=True).aggregate(
        total=Sum(F('stock_quantity') * F('price'))
    )['total'] or 0

    recent_movements = StockMovement.objects.all()[:15]
    warehouses = Warehouse.objects.filter(active=True)

    context = {
        'total_products': total_products,
        'low_stock': low_stock,
        'low_stock_count': low_stock.count(),
        'out_of_stock_count': out_of_stock.count(),
        'total_value': total_value,
        'total_sale_value': total_sale_value,
        'recent_movements': recent_movements,
        'warehouses': warehouses,
    }
    return render(request, 'pos/inventory_dashboard.html', context)


@login_required
@module_required('inventory')
def stock_list(request):
    products = Product.objects.filter(active=True).select_related('category', 'supplier')
    search = request.GET.get('search', '')
    warehouse_id = request.GET.get('warehouse', '')

    if search:
        products = products.filter(
            Q(name__icontains=search) | Q(code_reference__icontains=search)
        )

    warehouses = Warehouse.objects.filter(active=True)

    if warehouse_id:
        warehouse = get_object_or_404(Warehouse, pk=warehouse_id)
        stock_data = []
        for product in products:
            ps = ProductStock.objects.filter(product=product, warehouse=warehouse).first()
            stock_data.append({
                'product': product,
                'quantity': ps.quantity if ps else 0,
            })
    else:
        stock_data = [{'product': p, 'quantity': p.stock_quantity} for p in products]

    context = {
        'stock_data': stock_data,
        'warehouses': warehouses,
        'search': search,
        'selected_warehouse': warehouse_id,
    }
    return render(request, 'pos/stock_list.html', context)


@login_required
@module_required('inventory')
def stock_movement_list(request):
    movements = StockMovement.objects.select_related('product', 'warehouse', 'created_by').all()
    search = request.GET.get('search', '')
    movement_type = request.GET.get('type', '')

    if search:
        movements = movements.filter(
            Q(product__name__icontains=search) | Q(reference__icontains=search)
        )
    if movement_type:
        movements = movements.filter(movement_type=movement_type)

    context = {
        'movements': movements[:100],
        'search': search,
        'movement_type': movement_type,
    }
    return render(request, 'pos/stock_movement_list.html', context)


@login_required
@module_required('inventory')
def stock_movement_create(request):
    if request.method == 'POST':
        form = StockMovementForm(request.POST)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.created_by = request.user
            movement.save()

            product = movement.product
            warehouse = movement.warehouse

            # Actualizar stock general del producto
            if movement.movement_type == 'in':
                product.stock_quantity += movement.quantity
            elif movement.movement_type in ('out', 'sale'):
                product.stock_quantity = max(0, product.stock_quantity - movement.quantity)
            elif movement.movement_type == 'adjustment':
                product.stock_quantity = movement.quantity
            elif movement.movement_type == 'transfer':
                product.stock_quantity = product.stock_quantity  # no cambia el total
            product.save(update_fields=['stock_quantity'])

            # Actualizar stock por bodega
            ps, _ = ProductStock.objects.get_or_create(product=product, warehouse=warehouse)
            if movement.movement_type == 'in':
                ps.quantity += movement.quantity
            elif movement.movement_type in ('out', 'sale'):
                ps.quantity = max(0, ps.quantity - movement.quantity)
            elif movement.movement_type == 'adjustment':
                ps.quantity = movement.quantity
            elif movement.movement_type == 'transfer':
                ps.quantity = max(0, ps.quantity - movement.quantity)
                if movement.warehouse_destination:
                    ps_dest, _ = ProductStock.objects.get_or_create(
                        product=product, warehouse=movement.warehouse_destination
                    )
                    ps_dest.quantity += movement.quantity
                    ps_dest.save()
            ps.save()

            messages.success(request, 'Movimiento de inventario registrado')
            return redirect('stock_movement_list')
    else:
        form = StockMovementForm()

    categories = Category.objects.filter(active=True)
    return render(request, 'pos/stock_movement_form.html', {'form': form, 'title': 'Nuevo Movimiento', 'categories': categories})


# === PUNTOS DE VENTA ===

@login_required
@module_required('pos')
def pos_station_list(request):
    stations = POSStation.objects.select_related('warehouse').all()
    return render(request, 'pos/pos_station_list.html', {'stations': stations})


@login_required
@module_required('pos')
def pos_station_create(request):
    if request.method == 'POST':
        form = POSStationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Punto de venta creado')
            return redirect('pos_station_list')
    else:
        form = POSStationForm()
    return render(request, 'pos/pos_station_form.html', {'form': form, 'title': 'Nuevo Punto de Venta'})


@login_required
@module_required('pos')
def pos_station_edit(request, pk):
    station = get_object_or_404(POSStation, pk=pk)
    if request.method == 'POST':
        form = POSStationForm(request.POST, instance=station)
        if form.is_valid():
            form.save()
            messages.success(request, 'Punto de venta actualizado')
            return redirect('pos_station_list')
    else:
        form = POSStationForm(instance=station)
    return render(request, 'pos/pos_station_form.html', {'form': form, 'title': 'Editar Punto de Venta'})


# === NOTAS CREDITO ===

@login_required
@module_required('invoicing')
def credit_note_list(request):
    notes = CreditNote.objects.all()
    context = {'notes': notes}
    return render(request, 'pos/credit_note_list.html', context)


@login_required
@module_required('invoicing')
def credit_note_create(request, invoice_pk=None):
    invoice = None
    if invoice_pk:
        invoice = get_object_or_404(Invoice, pk=invoice_pk)

    if request.method == 'POST':
        try:
            correction_concept_code = request.POST.get('correction_concept_code', '2')
            observation = request.POST.get('observation', '')
            invoice_id = request.POST.get('invoice_id')

            if invoice_id:
                invoice = Invoice.objects.get(pk=invoice_id)

            if not invoice or not invoice.factus_id:
                messages.error(request, 'Debe seleccionar una factura validada')
                return redirect('credit_note_list')

            reference_code = CreditNote.generate_reference_code()

            factus_items = []
            for item in invoice.items.all():
                factus_items.append(item.product.to_factus_dict(
                    quantity=item.quantity,
                    discount_rate=float(item.discount_rate),
                ))

            factus_payload = {
                'numbering_range_id': 9,
                'reference_code': reference_code,
                'correction_concept_code': correction_concept_code,
                'customization_id': '20',
                'bill_id': invoice.factus_id,
                'payment_method_code': invoice.payment_method_code,
                'observation': observation,
                'customer': invoice.customer.to_factus_dict(),
                'items': factus_items,
            }

            response = factus_client.create_credit_note(factus_payload)

            note = CreditNote.objects.create(
                reference_code=reference_code,
                invoice=invoice,
                correction_concept_code=correction_concept_code,
                customization_id='20',
                observation=observation,
                total=invoice.total,
                factus_response=response,
            )

            nc_resp_data = response.get('data', {})
            nc_data = nc_resp_data.get('credit_note', {}) if isinstance(nc_resp_data, dict) else {}
            if nc_data:
                note.factus_number = nc_data.get('number', '')
                note.factus_id = nc_data.get('id')
            note.status = 'validated'
            note.save()

            messages.success(request, f'Nota Credito {note.factus_number or reference_code} creada exitosamente')
            return redirect('credit_note_list')

        except Exception as e:
            messages.error(request, f'Error al crear nota credito: {str(e)}')

    validated_invoices = Invoice.objects.filter(status='validated')
    context = {
        'invoice': invoice,
        'validated_invoices': validated_invoices,
        'correction_concepts': CreditNote.CORRECTION_CONCEPTS,
    }
    return render(request, 'pos/credit_note_form.html', context)


@login_required
def credit_note_download_pdf(request, pk):
    note = get_object_or_404(CreditNote, pk=pk)
    if not note.factus_number:
        messages.error(request, 'Esta nota credito no tiene numero de Factus')
        return redirect('credit_note_list')
    try:
        response = factus_client.download_credit_note_pdf(note.factus_number)
        resp_data = response.json()
        pdf_base64 = resp_data.get('data', {}).get('pdf_base_64_encoded', '')
        if pdf_base64:
            pdf_bytes = base64.b64decode(pdf_base64)
            http_response = HttpResponse(pdf_bytes, content_type='application/pdf')
            http_response['Content-Disposition'] = f'inline; filename="nota_credito_{note.factus_number}.pdf"'
            return http_response
        messages.error(request, 'No se pudo obtener el PDF')
    except Exception as e:
        messages.error(request, f'Error al descargar PDF: {str(e)}')
    return redirect('credit_note_list')


@login_required
def credit_note_download_xml(request, pk):
    note = get_object_or_404(CreditNote, pk=pk)
    if not note.factus_number:
        messages.error(request, 'Esta nota credito no tiene numero de Factus')
        return redirect('credit_note_list')
    try:
        response = factus_client.download_credit_note_xml(note.factus_number)
        resp_data = response.json()
        xml_base64 = resp_data.get('data', {}).get('xml_base_64_encoded', '')
        file_name = resp_data.get('data', {}).get('file_name', note.factus_number)
        if xml_base64:
            xml_bytes = base64.b64decode(xml_base64)
            http_response = HttpResponse(xml_bytes, content_type='application/xml')
            http_response['Content-Disposition'] = f'attachment; filename="{file_name}.xml"'
            return http_response
        messages.error(request, 'No se pudo obtener el XML')
    except Exception as e:
        messages.error(request, f'Error al descargar XML: {str(e)}')
    return redirect('credit_note_list')


# === GASTOS ===

@login_required
@module_required('expenses')
def expense_list(request):
    expenses = Expense.objects.all()
    search = request.GET.get('search', '')
    if search:
        expenses = expenses.filter(
            Q(description__icontains=search) | Q(reference__icontains=search)
        )
    total = expenses.aggregate(total=Sum('amount'))['total'] or 0
    categories = ExpenseCategory.objects.all()
    context = {
        'expenses': expenses[:100],
        'search': search,
        'total': total,
        'categories': categories,
    }
    return render(request, 'pos/expense_list.html', context)


@login_required
@module_required('expenses')
def expense_create(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.created_by = request.user
            expense.save()
            messages.success(request, 'Gasto registrado')
            return redirect('expense_list')
    else:
        form = ExpenseForm()
    return render(request, 'pos/expense_form.html', {'form': form, 'title': 'Nuevo Gasto'})


@login_required
@module_required('expenses')
def expense_edit(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            messages.success(request, 'Gasto actualizado')
            return redirect('expense_list')
    else:
        form = ExpenseForm(instance=expense)
    return render(request, 'pos/expense_form.html', {'form': form, 'title': 'Editar Gasto'})


@login_required
@module_required('expenses')
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    if request.method == 'POST':
        expense.delete()
        messages.success(request, 'Gasto eliminado')
    return redirect('expense_list')


@login_required
@module_required('expenses')
def expense_category_create(request):
    if request.method == 'POST':
        form = ExpenseCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoria de gasto creada')
            return redirect('expense_list')
    else:
        form = ExpenseCategoryForm()
    return render(request, 'pos/expense_category_form.html', {'form': form})


# === MINI BALANCE / REPORTES ===

@login_required
@module_required('reports')
def mini_balance(request):
    today = timezone.now().date()
    period = request.GET.get('period', 'month')

    if period == 'today':
        start_date = today
        period_label = 'Hoy'
    elif period == 'week':
        start_date = today - timedelta(days=today.weekday())
        period_label = 'Esta semana'
    elif period == 'month':
        start_date = today.replace(day=1)
        period_label = 'Este mes'
    elif period == 'year':
        start_date = today.replace(month=1, day=1)
        period_label = 'Este ano'
    else:
        start_date = today.replace(day=1)
        period_label = 'Este mes'

    # Ingresos (ventas)
    invoices = Invoice.objects.filter(created_at__date__gte=start_date, status='validated')
    total_income = invoices.aggregate(total=Sum('total'))['total'] or Decimal('0')
    total_subtotal = invoices.aggregate(total=Sum('subtotal'))['total'] or Decimal('0')
    total_tax = invoices.aggregate(total=Sum('tax_total'))['total'] or Decimal('0')
    invoice_count = invoices.count()

    # Gastos
    expenses = Expense.objects.filter(date__gte=start_date)
    total_expenses = expenses.aggregate(total=Sum('amount'))['total'] or Decimal('0')
    expense_count = expenses.count()

    # Costo de productos vendidos
    items = InvoiceItem.objects.filter(invoice__created_at__date__gte=start_date, invoice__status='validated')
    total_cost = Decimal('0')
    for item in items:
        total_cost += item.product.cost_price * item.quantity

    # Utilidad bruta
    gross_profit = total_subtotal - total_cost

    # Utilidad neta
    net_profit = total_income - total_expenses - total_cost

    # Ventas por metodo de pago
    sales_by_method = invoices.values('payment_method_code').annotate(
        total=Sum('total'), count=Count('id')
    )

    # Gastos por categoria
    expenses_by_category = expenses.values('category__name').annotate(
        total=Sum('amount')
    ).order_by('-total')

    # Top productos vendidos
    top_products = items.values('product__name').annotate(
        total_qty=Sum('quantity'),
        total_revenue=Sum('subtotal')
    ).order_by('-total_revenue')[:10]

    # Top clientes
    top_customers = invoices.values('customer__names').annotate(
        total=Sum('total'), count=Count('id')
    ).order_by('-total')[:10]

    payment_method_names = dict(Invoice.PAYMENT_METHOD_CHOICES)

    context = {
        'period': period,
        'period_label': period_label,
        'start_date': start_date,
        'total_income': total_income,
        'total_subtotal': total_subtotal,
        'total_tax': total_tax,
        'invoice_count': invoice_count,
        'total_expenses': total_expenses,
        'expense_count': expense_count,
        'total_cost': total_cost,
        'gross_profit': gross_profit,
        'net_profit': net_profit,
        'sales_by_method': sales_by_method,
        'expenses_by_category': expenses_by_category,
        'top_products': top_products,
        'top_customers': top_customers,
        'payment_method_names': payment_method_names,
    }
    return render(request, 'pos/mini_balance.html', context)


# === PERFIL DE NEGOCIO ===

@login_required
def business_profile_view(request):
    profile, created = BusinessProfile.objects.get_or_create(
        user=request.user,
        defaults={'business_name': request.user.username}
    )
    if request.method == 'POST':
        form = BusinessProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado')
            return redirect('business_profile')
    else:
        form = BusinessProfileForm(instance=profile)

    context = {'form': form, 'profile': profile}
    return render(request, 'pos/business_profile.html', context)


# === MODULOS Y SUSCRIPCIONES ===

@login_required
def module_plans_view(request):
    plans = ModulePlan.objects.filter(active=True)
    profile = getattr(request.user, 'business_profile', None)

    module_field_map = {
        'pos': 'has_pos', 'inventory': 'has_inventory', 'invoicing': 'has_invoicing',
        'customer_tracking': 'has_customer_tracking', 'reports': 'has_reports',
        'expenses': 'has_expenses', 'multi_pos': 'has_multi_pos',
        'accounting': 'has_accounting', 'hotel': 'has_hotel', 'restaurant': 'has_restaurant',
        'parking': 'has_parking', 'hr': 'has_hr', 'purchases': 'has_purchases',
    }

    active_modules = set()
    if profile:
        for code, field in module_field_map.items():
            if getattr(profile, field, False):
                active_modules.add(code)

    # Agrupar por categoria
    category_map = {
        'pos': 'ventas', 'invoicing': 'ventas', 'customer_tracking': 'ventas', 'multi_pos': 'ventas',
        'inventory': 'inventario', 'purchases': 'inventario',
        'accounting': 'finanzas', 'reports': 'finanzas', 'expenses': 'finanzas',
        'hotel': 'operaciones', 'restaurant': 'operaciones', 'parking': 'operaciones',
        'hr': 'rrhh',
    }
    category_names = {
        'ventas': 'Ventas & POS',
        'inventario': 'Inventario & Compras',
        'finanzas': 'Finanzas & Contabilidad',
        'operaciones': 'Operaciones',
        'rrhh': 'Recursos Humanos',
    }

    grouped_plans = {}
    for plan in plans:
        cat = category_map.get(plan.code, 'otros')
        if cat not in grouped_plans:
            grouped_plans[cat] = {'name': category_names.get(cat, cat), 'plans': []}
        grouped_plans[cat]['plans'].append(plan)

    context = {
        'grouped_plans': grouped_plans,
        'plans': plans,
        'active_modules': active_modules,
    }
    return render(request, 'pos/module_plans.html', context)


MODULE_FIELD_MAP = {
    'pos': 'has_pos', 'inventory': 'has_inventory', 'invoicing': 'has_invoicing',
    'customer_tracking': 'has_customer_tracking', 'reports': 'has_reports',
    'expenses': 'has_expenses', 'multi_pos': 'has_multi_pos',
    'accounting': 'has_accounting', 'hotel': 'has_hotel', 'restaurant': 'has_restaurant',
    'parking': 'has_parking', 'hr': 'has_hr', 'purchases': 'has_purchases',
}


@login_required
def subscription_request(request, plan_pk):
    plan = get_object_or_404(ModulePlan, pk=plan_pk, active=True)
    profile = getattr(request.user, 'business_profile', None)

    # Verificar si ya tiene el modulo activo
    already_active = False
    if profile:
        field = MODULE_FIELD_MAP.get(plan.code)
        if field and getattr(profile, field, False):
            already_active = True

    if already_active:
        messages.info(request, f'El modulo "{plan.name}" ya esta activo en tu cuenta.')
        return redirect('module_plans')

    if request.method == 'POST':
        form = SubscriptionRequestForm(request.POST)
        if form.is_valid():
            today = timezone.now().date()
            Subscription.objects.create(
                user=request.user,
                module=plan,
                start_date=today,
                end_date=today + timedelta(days=30),
                status='active',
                payment_method=form.cleaned_data['payment_method'],
                payment_reference=form.cleaned_data['payment_reference'],
                amount_paid=plan.monthly_price,
                notes=form.cleaned_data.get('notes', ''),
            )
            # Activar modulo automaticamente (pago simulado)
            if profile:
                field = MODULE_FIELD_MAP.get(plan.code)
                if field:
                    setattr(profile, field, True)
                    profile.save()
            messages.success(request, f'Pago procesado exitosamente! El modulo "{plan.name}" ha sido activado por 30 dias.')
            return redirect('module_plans')
    else:
        form = SubscriptionRequestForm()

    return render(request, 'pos/activate_module.html', {'form': form, 'plan': plan})


@login_required
def subscription_cancel(request, plan_pk):
    """Desactivar/cancelar un modulo."""
    plan = get_object_or_404(ModulePlan, pk=plan_pk, active=True)
    profile = getattr(request.user, 'business_profile', None)

    if request.method == 'POST':
        # Cancelar suscripciones activas de este modulo
        Subscription.objects.filter(
            user=request.user, module=plan, status='active'
        ).update(status='cancelled')

        # Desactivar el modulo en el perfil
        if profile:
            field = MODULE_FIELD_MAP.get(plan.code)
            if field:
                setattr(profile, field, False)
                profile.save()

        messages.warning(request, f'El modulo "{plan.name}" ha sido desactivado.')
        return redirect('module_plans')

    return render(request, 'pos/deactivate_module.html', {'plan': plan})


@login_required
def my_subscriptions(request):
    subscriptions = Subscription.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'pos/my_subscriptions.html', {'subscriptions': subscriptions})


# === API ENDPOINTS PARA POS (AJAX) ===

@login_required
def api_search_products(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(active=True)
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(code_reference__icontains=query) | Q(barcode__icontains=query)
        )
    data = [{
        'id': p.id,
        'code_reference': p.code_reference,
        'name': p.name,
        'price': str(p.price),
        'tax_rate': p.tax_rate,
        'stock_quantity': str(p.stock_quantity),
    } for p in products[:20]]
    return JsonResponse(data, safe=False)


@login_required
def api_search_customers(request):
    query = request.GET.get('q', '')
    customers = Customer.objects.all()
    if query:
        customers = customers.filter(
            Q(names__icontains=query) | Q(identification__icontains=query)
        )
    data = [{
        'id': c.id,
        'identification': c.identification,
        'names': c.names,
        'email': c.email,
    } for c in customers[:20]]
    return JsonResponse(data, safe=False)


@login_required
def api_create_quick_customer(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Metodo no permitido'}, status=405)
    try:
        data = json.loads(request.body)
        customer = Customer.objects.create(
            identification_document_id=data.get('identification_document_id', '3'),
            identification=data['identification'],
            names=data['names'],
            email=data.get('email', ''),
            phone=data.get('phone', ''),
            address=data.get('address', ''),
        )
        return JsonResponse({
            'id': customer.id,
            'identification': customer.identification,
            'names': customer.names,
            'email': customer.email,
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
def api_create_quick_product(request):
    """Crear producto rapido via AJAX (modal)."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Metodo no permitido'}, status=405)
    try:
        data = json.loads(request.body)
        code = data.get('code_reference', '').strip()
        name = data.get('name', '').strip()
        price = data.get('price', 0)

        if not code or not name:
            return JsonResponse({'error': 'Codigo y nombre son obligatorios'}, status=400)

        if Product.objects.filter(code_reference=code).exists():
            return JsonResponse({'error': f'Ya existe un producto con el codigo "{code}"'}, status=400)

        product = Product.objects.create(
            code_reference=code,
            name=name,
            price=price,
            cost_price=data.get('cost_price', 0),
            tax_rate=data.get('tax_rate', '19.00'),
            category_id=data.get('category_id') or None,
            stock_quantity=data.get('stock_quantity', 0),
            min_stock=data.get('min_stock', 0),
        )
        return JsonResponse({
            'id': product.id,
            'code_reference': product.code_reference,
            'name': product.name,
            'price': str(product.price),
            'display': str(product),
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


# === GESTION DE USUARIOS DE EMPRESA ===

@login_required
@company_owner_required
def company_users_list(request):
    profile = request.user.business_profile
    employees = CompanyUser.objects.filter(company=profile).select_related('user').order_by('-created_at')
    return render(request, 'pos/company_user_list.html', {
        'employees': employees,
        'title': 'Usuarios de la Empresa',
    })


@login_required
@company_owner_required
def company_user_create(request):
    profile = request.user.business_profile
    if request.method == 'POST':
        form = CompanyUserCreateForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = User.objects.create_user(
                username=cd['username'],
                email=cd.get('email', ''),
                password=cd['password1'],
                first_name=cd.get('first_name', ''),
                last_name=cd.get('last_name', ''),
            )
            CompanyUser.objects.create(
                user=user,
                company=profile,
                role=cd['role'],
                can_pos=cd.get('can_pos', False),
                can_inventory=cd.get('can_inventory', False),
                can_invoicing=cd.get('can_invoicing', False),
                can_customer_tracking=cd.get('can_customer_tracking', False),
                can_reports=cd.get('can_reports', False),
                can_expenses=cd.get('can_expenses', False),
                can_multi_pos=cd.get('can_multi_pos', False),
                can_accounting=cd.get('can_accounting', False),
                can_hotel=cd.get('can_hotel', False),
                can_restaurant=cd.get('can_restaurant', False),
                can_parking=cd.get('can_parking', False),
                can_hr=cd.get('can_hr', False),
                can_purchases=cd.get('can_purchases', False),
            )
            messages.success(request, f'Usuario "{user.username}" creado exitosamente.')
            return redirect('company_users_list')
    else:
        form = CompanyUserCreateForm()
    return render(request, 'pos/company_user_form.html', {
        'form': form,
        'title': 'Crear Usuario',
        'profile': profile,
    })


@login_required
@company_owner_required
def company_user_edit(request, pk):
    profile = request.user.business_profile
    cu = get_object_or_404(CompanyUser, pk=pk, company=profile)

    if request.method == 'POST':
        form = CompanyUserEditForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            cu.role = cd['role']
            cu.is_active = cd.get('is_active', True)
            cu.can_pos = cd.get('can_pos', False)
            cu.can_inventory = cd.get('can_inventory', False)
            cu.can_invoicing = cd.get('can_invoicing', False)
            cu.can_customer_tracking = cd.get('can_customer_tracking', False)
            cu.can_reports = cd.get('can_reports', False)
            cu.can_expenses = cd.get('can_expenses', False)
            cu.can_multi_pos = cd.get('can_multi_pos', False)
            cu.can_accounting = cd.get('can_accounting', False)
            cu.can_hotel = cd.get('can_hotel', False)
            cu.can_restaurant = cd.get('can_restaurant', False)
            cu.can_parking = cd.get('can_parking', False)
            cu.can_hr = cd.get('can_hr', False)
            cu.can_purchases = cd.get('can_purchases', False)
            cu.save()
            messages.success(request, f'Usuario "{cu.user.username}" actualizado.')
            return redirect('company_users_list')
    else:
        form = CompanyUserEditForm(initial={
            'role': cu.role,
            'is_active': cu.is_active,
            'can_pos': cu.can_pos,
            'can_inventory': cu.can_inventory,
            'can_invoicing': cu.can_invoicing,
            'can_customer_tracking': cu.can_customer_tracking,
            'can_reports': cu.can_reports,
            'can_expenses': cu.can_expenses,
            'can_multi_pos': cu.can_multi_pos,
            'can_accounting': cu.can_accounting,
            'can_hotel': cu.can_hotel,
            'can_restaurant': cu.can_restaurant,
            'can_parking': cu.can_parking,
            'can_hr': cu.can_hr,
            'can_purchases': cu.can_purchases,
        })
    return render(request, 'pos/company_user_form.html', {
        'form': form,
        'title': f'Editar Usuario: {cu.user.username}',
        'profile': profile,
        'editing': True,
        'company_user': cu,
    })


@login_required
@company_owner_required
def company_user_delete(request, pk):
    profile = request.user.business_profile
    cu = get_object_or_404(CompanyUser, pk=pk, company=profile)
    if request.method == 'POST':
        username = cu.user.username
        cu.user.is_active = False
        cu.user.save()
        cu.is_active = False
        cu.save()
        messages.warning(request, f'Usuario "{username}" desactivado.')
        return redirect('company_users_list')
    return render(request, 'pos/company_user_confirm_delete.html', {
        'company_user': cu,
    })


# === SUPER ADMIN (ProPOS) ===

@login_required
def superadmin_companies(request):
    if not request.user.is_superuser:
        messages.error(request, 'Acceso denegado.')
        return redirect('dashboard')
    companies = BusinessProfile.objects.all().select_related('user').order_by('-created_at')
    total_users = User.objects.count()
    total_employees = CompanyUser.objects.count()
    return render(request, 'pos/superadmin_companies.html', {
        'companies': companies,
        'total_companies': companies.count(),
        'total_users': total_users,
        'total_employees': total_employees,
    })


@login_required
def superadmin_company_detail(request, pk):
    if not request.user.is_superuser:
        messages.error(request, 'Acceso denegado.')
        return redirect('dashboard')
    company = get_object_or_404(BusinessProfile, pk=pk)
    employees = CompanyUser.objects.filter(company=company).select_related('user')
    subscriptions = Subscription.objects.filter(user=company.user).order_by('-created_at')

    MODULE_FIELDS = [
        ('has_pos', 'POS'), ('has_inventory', 'Inventario'), ('has_invoicing', 'Facturacion'),
        ('has_customer_tracking', 'CRM'), ('has_reports', 'Reportes'), ('has_expenses', 'Gastos'),
        ('has_multi_pos', 'Multi POS'), ('has_accounting', 'Contabilidad'), ('has_hotel', 'Hotel'),
        ('has_restaurant', 'Restaurante'), ('has_parking', 'Parqueadero'), ('has_hr', 'RRHH'),
        ('has_purchases', 'Compras'),
    ]
    modules_status = [(name, getattr(company, field)) for field, name in MODULE_FIELDS]

    return render(request, 'pos/superadmin_company_detail.html', {
        'company': company,
        'employees': employees,
        'subscriptions': subscriptions,
        'modules_status': modules_status,
    })
