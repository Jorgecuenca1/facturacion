from django.urls import path
from . import views

app_name = 'compras'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Ordenes de Compra
    path('ordenes/', views.orden_list, name='orden_list'),
    path('ordenes/nueva/', views.orden_create, name='orden_create'),
    path('ordenes/<int:pk>/', views.orden_detail, name='orden_detail'),
    path('ordenes/<int:pk>/enviar/', views.orden_enviar, name='orden_enviar'),
    path('ordenes/<int:pk>/cancelar/', views.orden_cancelar, name='orden_cancelar'),

    # Recepciones
    path('ordenes/<int:orden_pk>/recepcion/', views.recepcion_create, name='recepcion_create'),
    path('recepciones/', views.recepcion_list, name='recepcion_list'),
    path('recepciones/<int:pk>/', views.recepcion_detail, name='recepcion_detail'),
]
