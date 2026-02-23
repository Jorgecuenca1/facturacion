from django.urls import path
from . import views

app_name = 'hotel'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Tipos de habitacion
    path('tipos/', views.tipo_habitacion_list, name='tipo_habitacion_list'),
    path('tipos/nuevo/', views.tipo_habitacion_create, name='tipo_habitacion_create'),
    path('tipos/<int:pk>/editar/', views.tipo_habitacion_edit, name='tipo_habitacion_edit'),

    # Habitaciones
    path('habitaciones/', views.habitacion_list, name='habitacion_list'),
    path('habitaciones/nueva/', views.habitacion_create, name='habitacion_create'),
    path('habitaciones/<int:pk>/editar/', views.habitacion_edit, name='habitacion_edit'),

    # Huespedes
    path('huespedes/', views.huesped_list, name='huesped_list'),
    path('huespedes/nuevo/', views.huesped_create, name='huesped_create'),
    path('huespedes/<int:pk>/editar/', views.huesped_edit, name='huesped_edit'),

    # Reservas
    path('reservas/', views.reserva_list, name='reserva_list'),
    path('reservas/nueva/', views.reserva_create, name='reserva_create'),
    path('reservas/<int:pk>/', views.reserva_detail, name='reserva_detail'),
    path('reservas/<int:pk>/confirmar/', views.reserva_confirmar, name='reserva_confirmar'),
    path('reservas/<int:pk>/cancelar/', views.reserva_cancelar, name='reserva_cancelar'),
    path('reservas/<int:pk>/checkin/', views.reserva_checkin, name='reserva_checkin'),

    # Hospedajes
    path('hospedajes/', views.hospedaje_list, name='hospedaje_list'),
    path('hospedajes/<int:pk>/', views.hospedaje_detail, name='hospedaje_detail'),
    path('hospedajes/<int:pk>/consumo/', views.hospedaje_consumo_add, name='hospedaje_consumo_add'),
    path('hospedajes/<int:pk>/pago/', views.hospedaje_pago_add, name='hospedaje_pago_add'),
    path('hospedajes/<int:pk>/checkout/', views.hospedaje_checkout, name='hospedaje_checkout'),
]
