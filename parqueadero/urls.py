from django.urls import path
from . import views

app_name = 'parqueadero'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Tipos de Vehiculo
    path('tipos/', views.tipo_vehiculo_list, name='tipo_vehiculo_list'),
    path('tipos/nuevo/', views.tipo_vehiculo_create, name='tipo_vehiculo_create'),
    path('tipos/<int:pk>/editar/', views.tipo_vehiculo_edit, name='tipo_vehiculo_edit'),

    # Espacios
    path('espacios/', views.espacio_list, name='espacio_list'),
    path('espacios/nuevo/', views.espacio_create, name='espacio_create'),
    path('espacios/<int:pk>/editar/', views.espacio_edit, name='espacio_edit'),

    # Vehiculos
    path('vehiculos/', views.vehiculo_list, name='vehiculo_list'),
    path('vehiculos/nuevo/', views.vehiculo_create, name='vehiculo_create'),
    path('vehiculos/<int:pk>/editar/', views.vehiculo_edit, name='vehiculo_edit'),

    # Tickets
    path('tickets/', views.ticket_list, name='ticket_list'),
    path('tickets/entrada/', views.ticket_entrada, name='ticket_entrada'),
    path('tickets/<int:pk>/salida/', views.ticket_salida, name='ticket_salida'),

    # Abonos Mensuales
    path('abonos/', views.abono_list, name='abono_list'),
    path('abonos/nuevo/', views.abono_create, name='abono_create'),
]
