from django.urls import path
from . import views

app_name = 'nomina'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Empleados
    path('empleados/', views.empleado_list, name='empleado_list'),
    path('empleados/nuevo/', views.empleado_create, name='empleado_create'),
    path('empleados/<int:pk>/', views.empleado_detail, name='empleado_detail'),
    path('empleados/<int:pk>/editar/', views.empleado_edit, name='empleado_edit'),

    # Tipos de empleado
    path('tipos-empleado/', views.tipo_empleado_list, name='tipo_empleado_list'),
    path('tipos-empleado/nuevo/', views.tipo_empleado_create, name='tipo_empleado_create'),
    path('tipos-empleado/<int:pk>/editar/', views.tipo_empleado_edit, name='tipo_empleado_edit'),

    # Conceptos de nomina
    path('conceptos/', views.concepto_list, name='concepto_list'),
    path('conceptos/nuevo/', views.concepto_create, name='concepto_create'),
    path('conceptos/<int:pk>/editar/', views.concepto_edit, name='concepto_edit'),

    # Periodos de nomina
    path('periodos/', views.periodo_list, name='periodo_list'),
    path('periodos/nuevo/', views.periodo_create, name='periodo_create'),

    # Generacion de nomina
    path('periodos/<int:periodo_pk>/generar/', views.nomina_generar, name='nomina_generar'),

    # Nominas
    path('nominas/', views.nomina_list, name='nomina_list'),
    path('nominas/periodo/<int:periodo_pk>/', views.nomina_list_periodo, name='nomina_list_periodo'),
    path('nominas/<int:pk>/', views.nomina_detail, name='nomina_detail'),
    path('nominas/<int:pk>/aprobar/', views.nomina_aprobar, name='nomina_aprobar'),
    path('nominas/<int:pk>/pagar/', views.nomina_pagar, name='nomina_pagar'),
]
