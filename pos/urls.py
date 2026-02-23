from django.urls import path
from . import views

urlpatterns = [
    # Autenticacion
    path('login/', views.login_view, name='login'),
    path('registro/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Landing & Dashboard
    path('', views.landing_page, name='landing'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # POS
    path('pos/', views.pos_view, name='pos'),
    path('pos/create-invoice/', views.pos_create_invoice, name='pos_create_invoice'),

    # Sesiones de caja
    path('pos/sesiones/', views.pos_session_list, name='pos_session_list'),
    path('pos/sesiones/abrir/', views.pos_session_open, name='pos_session_open'),
    path('pos/sesiones/<int:pk>/cerrar/', views.pos_session_close, name='pos_session_close'),

    # Puntos de venta
    path('pos/puntos/', views.pos_station_list, name='pos_station_list'),
    path('pos/puntos/nuevo/', views.pos_station_create, name='pos_station_create'),
    path('pos/puntos/<int:pk>/editar/', views.pos_station_edit, name='pos_station_edit'),

    # Facturas
    path('facturas/', views.invoice_list, name='invoice_list'),
    path('facturas/nueva/', views.invoice_create_form, name='invoice_create'),
    path('facturas/<int:pk>/', views.invoice_detail, name='invoice_detail'),
    path('facturas/<int:pk>/imprimir/', views.invoice_print, name='invoice_print'),
    path('facturas/<int:pk>/pdf/', views.invoice_download_pdf, name='invoice_download_pdf'),
    path('facturas/<int:pk>/xml/', views.invoice_download_xml, name='invoice_download_xml'),
    path('facturas/<int:pk>/email/', views.invoice_send_email, name='invoice_send_email'),

    # Clientes
    path('clientes/', views.customer_list, name='customer_list'),
    path('clientes/nuevo/', views.customer_create, name='customer_create'),
    path('clientes/<int:pk>/', views.customer_detail, name='customer_detail'),
    path('clientes/<int:pk>/editar/', views.customer_edit, name='customer_edit'),
    path('clientes/<int:pk>/eliminar/', views.customer_delete, name='customer_delete'),
    path('clientes/<int:customer_pk>/interaccion/', views.customer_interaction_create, name='customer_interaction_create'),

    # Productos
    path('productos/', views.product_list, name='product_list'),
    path('productos/nuevo/', views.product_create, name='product_create'),
    path('productos/<int:pk>/editar/', views.product_edit, name='product_edit'),
    path('productos/<int:pk>/eliminar/', views.product_delete, name='product_delete'),

    # Inventario
    path('inventario/', views.inventory_dashboard, name='inventory_dashboard'),
    path('inventario/stock/', views.stock_list, name='stock_list'),
    path('inventario/movimientos/', views.stock_movement_list, name='stock_movement_list'),
    path('inventario/movimientos/nuevo/', views.stock_movement_create, name='stock_movement_create'),

    # Categorias
    path('categorias/', views.category_list, name='category_list'),
    path('categorias/nueva/', views.category_create, name='category_create'),
    path('categorias/<int:pk>/editar/', views.category_edit, name='category_edit'),
    path('categorias/<int:pk>/eliminar/', views.category_delete, name='category_delete'),

    # Proveedores
    path('proveedores/', views.supplier_list, name='supplier_list'),
    path('proveedores/nuevo/', views.supplier_create, name='supplier_create'),
    path('proveedores/<int:pk>/editar/', views.supplier_edit, name='supplier_edit'),
    path('proveedores/<int:pk>/eliminar/', views.supplier_delete, name='supplier_delete'),

    # Bodegas
    path('bodegas/', views.warehouse_list, name='warehouse_list'),
    path('bodegas/nueva/', views.warehouse_create, name='warehouse_create'),
    path('bodegas/<int:pk>/editar/', views.warehouse_edit, name='warehouse_edit'),

    # Gastos
    path('gastos/', views.expense_list, name='expense_list'),
    path('gastos/nuevo/', views.expense_create, name='expense_create'),
    path('gastos/<int:pk>/editar/', views.expense_edit, name='expense_edit'),
    path('gastos/<int:pk>/eliminar/', views.expense_delete, name='expense_delete'),
    path('gastos/categorias/nueva/', views.expense_category_create, name='expense_category_create'),

    # Notas Credito
    path('notas-credito/', views.credit_note_list, name='credit_note_list'),
    path('notas-credito/nueva/', views.credit_note_create, name='credit_note_create'),
    path('notas-credito/nueva/<int:invoice_pk>/', views.credit_note_create, name='credit_note_create_from_invoice'),
    path('notas-credito/<int:pk>/pdf/', views.credit_note_download_pdf, name='credit_note_download_pdf'),
    path('notas-credito/<int:pk>/xml/', views.credit_note_download_xml, name='credit_note_download_xml'),

    # Reportes / Mini Balance
    path('reportes/', views.mini_balance, name='mini_balance'),

    # Perfil de negocio
    path('perfil/', views.business_profile_view, name='business_profile'),

    # Modulos y suscripciones
    path('modulos/', views.module_plans_view, name='module_plans'),
    path('modulos/<int:plan_pk>/suscribir/', views.subscription_request, name='subscription_request'),
    path('modulos/<int:plan_pk>/cancelar/', views.subscription_cancel, name='subscription_cancel'),
    path('suscripciones/', views.my_subscriptions, name='my_subscriptions'),

    # Gestion de usuarios de empresa
    path('usuarios/', views.company_users_list, name='company_users_list'),
    path('usuarios/nuevo/', views.company_user_create, name='company_user_create'),
    path('usuarios/<int:pk>/editar/', views.company_user_edit, name='company_user_edit'),
    path('usuarios/<int:pk>/eliminar/', views.company_user_delete, name='company_user_delete'),

    # Super Admin ProPOS
    path('admin-propos/', views.superadmin_companies, name='superadmin_companies'),
    path('admin-propos/empresa/<int:pk>/', views.superadmin_company_detail, name='superadmin_company_detail'),

    # API endpoints (AJAX)
    path('api/products/search/', views.api_search_products, name='api_search_products'),
    path('api/customers/search/', views.api_search_customers, name='api_search_customers'),
    path('api/customers/quick-create/', views.api_create_quick_customer, name='api_create_quick_customer'),
    path('api/products/quick-create/', views.api_create_quick_product, name='api_create_quick_product'),
]
