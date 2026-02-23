from django.urls import path
from . import views

app_name = 'contabilidad'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('plan-cuentas/', views.plan_cuentas_list, name='plan_cuentas_list'),
    path('plan-cuentas/nueva/', views.plan_cuentas_create, name='plan_cuentas_create'),
    path('plan-cuentas/<int:pk>/editar/', views.plan_cuentas_edit, name='plan_cuentas_edit'),
    path('asientos/', views.asiento_list, name='asiento_list'),
    path('asientos/nuevo/', views.asiento_create, name='asiento_create'),
    path('asientos/<int:pk>/', views.asiento_detail, name='asiento_detail'),
    path('asientos/<int:pk>/contabilizar/', views.asiento_contabilizar, name='asiento_contabilizar'),
    path('reportes/balance/', views.balance_general, name='balance_general'),
    path('reportes/resultados/', views.estado_resultados, name='estado_resultados'),
    path('reportes/diario/', views.libro_diario, name='libro_diario'),
    path('reportes/mayor/', views.libro_mayor, name='libro_mayor'),
]
