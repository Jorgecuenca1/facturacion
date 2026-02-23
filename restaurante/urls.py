from django.urls import path
from . import views

app_name = 'restaurante'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Mesas
    path('mesas/', views.mesa_list, name='mesa_list'),
    path('mesas/nueva/', views.mesa_create, name='mesa_create'),
    path('mesas/<int:pk>/editar/', views.mesa_edit, name='mesa_edit'),

    # Categorias del menu
    path('categorias/', views.categoria_menu_list, name='categoria_menu_list'),
    path('categorias/nueva/', views.categoria_menu_create, name='categoria_menu_create'),
    path('categorias/<int:pk>/editar/', views.categoria_menu_edit, name='categoria_menu_edit'),

    # Menu
    path('menu/', views.menu_list, name='menu_list'),
    path('menu/nuevo/', views.item_menu_create, name='item_menu_create'),
    path('menu/<int:pk>/editar/', views.item_menu_edit, name='item_menu_edit'),

    # Ordenes
    path('ordenes/', views.orden_list, name='orden_list'),
    path('ordenes/nueva/', views.orden_create, name='orden_create'),
    path('ordenes/<int:pk>/', views.orden_detail, name='orden_detail'),
    path('ordenes/<int:pk>/agregar-item/', views.orden_agregar_item, name='orden_agregar_item'),
    path('ordenes/<int:pk>/cerrar/', views.orden_cerrar, name='orden_cerrar'),

    # Cocina
    path('cocina/', views.cocina_view, name='cocina'),
    path('cocina/actualizar-item/', views.cocina_actualizar_item, name='cocina_actualizar_item'),

    # Reservas
    path('reservas/', views.reserva_list, name='reserva_list'),
    path('reservas/nueva/', views.reserva_create, name='reserva_create'),
    path('reservas/<int:pk>/editar/', views.reserva_edit, name='reserva_edit'),
]
