from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("pos.urls")),
    path("contabilidad/", include("contabilidad.urls", namespace="contabilidad")),
    path("hotel/", include("hotel.urls", namespace="hotel")),
    path("restaurante/", include("restaurante.urls", namespace="restaurante")),
    path("parqueadero/", include("parqueadero.urls", namespace="parqueadero")),
    path("nomina/", include("nomina.urls", namespace="nomina")),
    path("compras/", include("compras.urls", namespace="compras")),
]
