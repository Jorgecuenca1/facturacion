"""
Script para generar el documento Word con la informacion requerida
para el registro de Derechos de Autor ante la DNDA de Colombia.
"""
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
import os

doc = Document()

# Configurar margenes
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3)
    section.right_margin = Cm(2.5)

# Estilos
style = doc.styles['Normal']
font = style.font
font.name = 'Arial'
font.size = Pt(11)


def add_heading_custom(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0, 51, 102)
    return h


def add_bold_paragraph(bold_text, normal_text=""):
    p = doc.add_paragraph()
    run = p.add_run(bold_text)
    run.bold = True
    if normal_text:
        p.add_run(normal_text)
    return p


# =====================================================================
# PORTADA
# =====================================================================
doc.add_paragraph("")
doc.add_paragraph("")

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("REGISTRO DE OBRA DE SOPORTE LOGICO (SOFTWARE)")
run.bold = True
run.font.size = Pt(20)
run.font.color.rgb = RGBColor(0, 51, 102)

doc.add_paragraph("")

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run("SISTEMA DE PUNTO DE VENTA Y FACTURACION ELECTRONICA")
run.bold = True
run.font.size = Pt(16)
run.font.color.rgb = RGBColor(0, 51, 102)

doc.add_paragraph("")

name = doc.add_paragraph()
name.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = name.add_run('"FactuPOS Colombia"')
run.bold = True
run.font.size = Pt(18)
run.font.color.rgb = RGBColor(0, 102, 153)

doc.add_paragraph("")
doc.add_paragraph("")

info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = info.add_run("Documento de Descripcion del Programa\n")
run.font.size = Pt(12)
run = info.add_run("(Conforme al Decreto 1066 de 2015, articulo 2.6.1.3.5, numeral 4)")
run.font.size = Pt(10)
run.italic = True

doc.add_paragraph("")
doc.add_paragraph("")
doc.add_paragraph("")

date_p = doc.add_paragraph()
date_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = date_p.add_run("Febrero 2026")
run.font.size = Pt(12)

doc.add_page_break()

# =====================================================================
# TABLA DE CONTENIDO
# =====================================================================
add_heading_custom("TABLA DE CONTENIDO", level=1)
toc_items = [
    "1. Informacion General del Programa",
    "2. Descripcion General del Software",
    "3. Funciones del Programa",
    "   3.1. Modulo de Punto de Venta (POS)",
    "   3.2. Modulo de Facturacion Electronica",
    "   3.3. Modulo de Gestion de Inventario",
    "   3.4. Modulo de Gestion de Clientes",
    "   3.5. Modulo de Gestion de Gastos",
    "   3.6. Modulo de Reportes y Balance Financiero",
    "   3.7. Modulo de Multi Punto de Venta",
    "   3.8. Modulo de Administracion y Suscripciones",
    "4. Arquitectura Tecnica del Sistema",
    "5. Modelos de Datos",
    "6. Integracion con API de Facturacion Electronica (Factus)",
    "7. Seguridad del Sistema",
    "8. Requisitos Tecnicos",
    "9. Manual de Usuario",
    "   9.1. Acceso al Sistema",
    "   9.2. Dashboard Principal",
    "   9.3. Uso del Punto de Venta",
    "   9.4. Gestion de Facturas",
    "   9.5. Gestion de Inventario",
    "   9.6. Gestion de Clientes",
    "   9.7. Gestion de Gastos",
    "   9.8. Reportes y Balance",
    "   9.9. Notas Credito",
    "   9.10. Configuracion del Perfil de Negocio",
    "   9.11. Modulos y Suscripciones",
]
for item in toc_items:
    p = doc.add_paragraph(item)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)

doc.add_page_break()

# =====================================================================
# 1. INFORMACION GENERAL DEL PROGRAMA
# =====================================================================
add_heading_custom("1. INFORMACION GENERAL DEL PROGRAMA", level=1)

table = doc.add_table(rows=10, cols=2)
table.style = 'Light Grid Accent 1'
table.alignment = WD_TABLE_ALIGNMENT.CENTER

data = [
    ("Nombre del programa:", "FactuPOS Colombia - Sistema de Punto de Venta y Facturacion Electronica"),
    ("Version:", "1.0"),
    ("Tipo de obra:", "Soporte logico (Software)"),
    ("Lenguaje de programacion:", "Python 3.12+"),
    ("Framework principal:", "Django 5.0+"),
    ("Base de datos:", "SQLite3 / Compatible con PostgreSQL"),
    ("Plataforma:", "Aplicacion Web (navegador)"),
    ("Fecha de creacion:", "2025"),
    ("Pais de origen:", "Colombia"),
    ("Clasificacion:", "Software de gestion empresarial - Punto de Venta y Facturacion Electronica"),
]

for i, (label, value) in enumerate(data):
    table.rows[i].cells[0].text = label
    table.rows[i].cells[1].text = value
    # Bold the labels
    for paragraph in table.rows[i].cells[0].paragraphs:
        for run in paragraph.runs:
            run.bold = True

doc.add_paragraph("")

# =====================================================================
# 2. DESCRIPCION GENERAL DEL SOFTWARE
# =====================================================================
add_heading_custom("2. DESCRIPCION GENERAL DEL SOFTWARE", level=1)

doc.add_paragraph(
    "FactuPOS Colombia es un sistema integral de Punto de Venta (POS) y Facturacion Electronica "
    "disenado especificamente para el mercado colombiano. El software permite a comerciantes, "
    "emprendedores y empresas de diferentes sectores (droguerias, restaurantes, tiendas, minimercados, "
    "ferreterias, panaderias, papelerias, talleres, entre otros) gestionar de manera eficiente sus "
    "operaciones comerciales diarias."
)

doc.add_paragraph(
    "El sistema se integra con la plataforma Factus (proveedor tecnologico autorizado por la DIAN) "
    "para la emision de facturas electronicas de venta y notas credito, cumpliendo con la normatividad "
    "vigente en Colombia para la facturacion electronica (Resolucion 000042 de 2020 de la DIAN y sus "
    "modificaciones)."
)

doc.add_paragraph(
    "El software esta desarrollado como una aplicacion web accesible desde cualquier navegador moderno, "
    "lo que permite su uso desde computadores, tablets y dispositivos moviles sin necesidad de "
    "instalacion de software adicional en el equipo del usuario."
)

add_bold_paragraph("Sectores objetivo del software:")
sectors = [
    "Droguerias y farmacias",
    "Restaurantes y cafeterias",
    "Tiendas de barrio y minimercados",
    "Ferreterias",
    "Panaderias y pasteleria",
    "Papelerias",
    "Peluquerias y salones de belleza",
    "Talleres mecanicos",
    "Comercios independientes en general",
]
for s in sectors:
    doc.add_paragraph(s, style='List Bullet')

doc.add_page_break()

# =====================================================================
# 3. FUNCIONES DEL PROGRAMA
# =====================================================================
add_heading_custom("3. FUNCIONES DEL PROGRAMA", level=1)

doc.add_paragraph(
    "El software FactuPOS Colombia esta organizado en modulos funcionales independientes que pueden "
    "activarse o desactivarse segun las necesidades del usuario. A continuacion se describen en detalle "
    "las funciones de cada modulo:"
)

# --- 3.1 POS ---
add_heading_custom("3.1. Modulo de Punto de Venta (POS)", level=2)

doc.add_paragraph(
    "Este modulo constituye el nucleo operativo del sistema, permitiendo la realizacion de ventas "
    "de manera agil e intuitiva."
)

add_bold_paragraph("Funciones principales:")
pos_functions = [
    "Interfaz de venta interactiva: Pantalla de punto de venta con busqueda rapida de productos por nombre, "
    "codigo de referencia o codigo de barras. Permite agregar multiples productos al carrito de compra con "
    "cantidades personalizables.",

    "Calculo automatico de impuestos: El sistema calcula automaticamente el IVA (0%, 5% o 19%) y otros "
    "tributos (INC, ICA) segun la configuracion de cada producto, desglosando subtotal, impuestos y total.",

    "Gestion de descuentos: Permite aplicar descuentos porcentuales por producto en cada venta, "
    "recalculando automaticamente los totales.",

    "Seleccion de metodo de pago: Soporte para multiples metodos de pago: Efectivo, Consignacion bancaria, "
    "Transferencia electronica, Tarjeta de credito, Tarjeta de debito u Otros medios.",

    "Forma de pago: Permite seleccionar entre pago de Contado o a Credito con fecha de vencimiento.",

    "Seleccion de cliente: Busqueda AJAX en tiempo real de clientes registrados. Incluye opcion de "
    "creacion rapida de cliente nuevo sin salir de la pantalla de venta.",

    "Generacion automatica de factura electronica: Al confirmar la venta, el sistema envia los datos "
    "a la API de Factus para validacion y generacion de la factura electronica con numero consecutivo "
    "asignado por la DIAN.",

    "Descuento automatico de inventario: Al confirmar la venta, el stock del producto se descuenta "
    "automaticamente y se registra el movimiento de inventario correspondiente.",

    "Gestion de sesiones de caja: Apertura y cierre de caja con control de montos. El sistema registra "
    "el monto de apertura, totaliza ventas por metodo de pago (efectivo, tarjeta, transferencia), "
    "calcula el efectivo esperado en caja y determina la diferencia al cierre.",

    "Gestion de puntos de venta (estaciones): Configuracion de multiples terminales de punto de venta, "
    "cada una con codigo unico y bodega asignada.",
]
for f in pos_functions:
    doc.add_paragraph(f, style='List Bullet')

# --- 3.2 Facturacion Electronica ---
add_heading_custom("3.2. Modulo de Facturacion Electronica", level=2)

doc.add_paragraph(
    "Este modulo gestiona todo el ciclo de vida de las facturas electronicas, cumpliendo con la "
    "normatividad colombiana vigente."
)

add_bold_paragraph("Funciones principales:")
inv_functions = [
    "Listado de facturas: Vista completa de todas las facturas emitidas con filtros por estado "
    "(Pendiente, Validada, Error) y busqueda por nombre de cliente, numero de Factus o codigo de referencia.",

    "Detalle de factura: Visualizacion completa de cada factura con informacion del cliente, items, "
    "impuestos, descuentos, totales y estado de validacion ante la DIAN.",

    "Impresion de factura: Vista optimizada para impresion con formato de factura electronica que "
    "incluye datos de la empresa, datos del cliente, items detallados, totales, informacion tributaria "
    "y numero de resolucion DIAN.",

    "Descarga de PDF: Descarga del documento PDF de la factura electronica directamente desde la "
    "plataforma Factus (formato oficial DIAN).",

    "Descarga de XML: Descarga del archivo XML de la factura electronica (formato estandar UBL 2.1 "
    "requerido por la DIAN).",

    "Envio por correo electronico: Envio automatico de la factura electronica al correo del cliente "
    "registrado, a traves de la plataforma Factus.",

    "Codigo de referencia unico: Generacion automatica de codigos de referencia unicos basados en UUID "
    "para cada factura.",
]
for f in inv_functions:
    doc.add_paragraph(f, style='List Bullet')

# --- 3.3 Inventario ---
add_heading_custom("3.3. Modulo de Gestion de Inventario", level=2)

doc.add_paragraph(
    "Modulo integral para el control y seguimiento del inventario de productos."
)

add_bold_paragraph("Funciones principales:")
inv_mgmt = [
    "Dashboard de inventario: Panel de control con indicadores clave: total de productos activos, "
    "productos con stock bajo, productos agotados, valor total del inventario (a costo y a precio de venta), "
    "y ultimos movimientos de inventario.",

    "Gestion de productos: Creacion, edicion y eliminacion de productos con campos completos: "
    "codigo de referencia unico, nombre, precio de venta (IVA incluido), precio de costo, tasa de impuesto "
    "(0%, 5%, 19%), tipo de tributo (IVA, INC, ICA), unidad de medida, codigo de barras, categoria, "
    "proveedor, stock actual y stock minimo.",

    "Calculo de margen de ganancia: El sistema calcula automaticamente el porcentaje de margen de ganancia "
    "basado en el precio de costo y el precio de venta de cada producto.",

    "Alertas de stock bajo: Identificacion automatica de productos cuyo stock actual es menor o igual "
    "al stock minimo configurado.",

    "Stock por bodega: Control de cantidades de stock diferenciado por cada bodega/almacen del negocio.",

    "Movimientos de inventario: Registro detallado de 5 tipos de movimientos: Entrada (compras), "
    "Salida (mermas, danos), Transferencia (entre bodegas), Ajuste (inventario fisico) y Venta "
    "(descuento automatico). Cada movimiento registra producto, bodega, cantidad, costo unitario, "
    "referencia, notas y usuario que lo realizo.",

    "Gestion de bodegas: Creacion y administracion de multiples bodegas/almacenes con designacion "
    "de bodega principal.",

    "Gestion de categorias: Clasificacion de productos por categorias personalizables.",

    "Gestion de proveedores: Base de datos de proveedores con informacion de contacto, NIT y estado activo.",

    "Busqueda y filtros avanzados: Filtrado de productos por nombre, codigo de referencia, categoria, "
    "estado de stock (bajo, agotado) y busqueda por bodega.",
]
for f in inv_mgmt:
    doc.add_paragraph(f, style='List Bullet')

# --- 3.4 Clientes ---
add_heading_custom("3.4. Modulo de Gestion de Clientes", level=2)

doc.add_paragraph(
    "Modulo para la administracion completa de la base de datos de clientes y su seguimiento comercial."
)

add_bold_paragraph("Funciones principales:")
client_functions = [
    "Base de datos de clientes: Registro completo de clientes con soporte para 11 tipos de documento "
    "de identificacion colombianos: Registro civil, Tarjeta de identidad, Cedula de ciudadania, "
    "Tarjeta de extranjeria, Cedula de extranjeria, NIT, Pasaporte, Documento de identificacion "
    "extranjero, PEP, NIT de otro pais y NUIP.",

    "Clasificacion tributaria: Configuracion de tipo de organizacion legal (Persona Juridica / Persona Natural) "
    "y tipo de tributo (No responsable de IVA, IVA e INC, No aplica, IVA) para cada cliente.",

    "Informacion de localizacion: Asociacion de municipio colombiano (codigo DIVIPOLE) a cada cliente.",

    "Creacion rapida de clientes: Endpoint API para creacion instantanea de clientes desde la interfaz "
    "de punto de venta sin interrumpir el flujo de venta.",

    "Seguimiento de clientes (CRM basico): Registro de interacciones con clientes en 7 tipos: "
    "Llamada telefonica, Correo electronico, Visita presencial, WhatsApp, Nota interna, Queja/Reclamo "
    "y Seguimiento. Cada interaccion incluye asunto, notas detalladas y fecha de proximo seguimiento.",

    "Historial de compras: Visualizacion del historial completo de compras del cliente con total "
    "acumulado y cantidad de facturas.",

    "Seguimientos pendientes: Alerta de seguimientos vencidos o pendientes por cliente.",

    "Conversion a formato Factus: Conversion automatica de datos del cliente al formato requerido "
    "por la API de Factus para la emision de facturas electronicas.",
]
for f in client_functions:
    doc.add_paragraph(f, style='List Bullet')

# --- 3.5 Gastos ---
add_heading_custom("3.5. Modulo de Gestion de Gastos", level=2)

doc.add_paragraph(
    "Modulo para el registro y control de los gastos operativos del negocio."
)

add_bold_paragraph("Funciones principales:")
expense_functions = [
    "Registro de gastos: Creacion de gastos con descripcion, categoria, monto, fecha, metodo de pago "
    "(Efectivo, Transferencia, Tarjeta, Nequi, Daviplata, Otro), numero de referencia y notas adicionales.",

    "Categorias de gastos: Creacion de categorias personalizadas para clasificar los gastos "
    "(arriendo, servicios, nomina, proveedores, etc.).",

    "Busqueda y filtros: Busqueda de gastos por descripcion o referencia.",

    "Totalizacion: Calculo automatico del total de gastos registrados.",

    "Trazabilidad: Registro automatico del usuario que crea cada gasto y fecha de creacion.",
]
for f in expense_functions:
    doc.add_paragraph(f, style='List Bullet')

# --- 3.6 Reportes ---
add_heading_custom("3.6. Modulo de Reportes y Balance Financiero", level=2)

doc.add_paragraph(
    "Modulo de inteligencia de negocios con reportes financieros y analisis de ventas."
)

add_bold_paragraph("Funciones principales:")
report_functions = [
    "Mini Balance financiero: Reporte financiero consolidado con seleccion de 4 periodos: "
    "Hoy, Esta semana, Este mes y Este ano.",

    "Indicadores financieros: Calculo automatico de: Total de ingresos (ventas), Total de subtotales, "
    "Total de impuestos recaudados, Total de gastos, Costo de productos vendidos (COGS), "
    "Utilidad bruta (subtotal - costo), Utilidad neta (ingresos - gastos - costo).",

    "Ventas por metodo de pago: Desglose de ventas totalizadas por cada metodo de pago "
    "(efectivo, tarjeta, transferencia, etc.).",

    "Gastos por categoria: Desglose de gastos agrupados por categoria, ordenados de mayor a menor.",

    "Top 10 productos vendidos: Ranking de los 10 productos mas vendidos por cantidad e ingresos generados.",

    "Top 10 clientes: Ranking de los 10 clientes con mayor volumen de compras y cantidad de facturas.",

    "Conteo de facturas: Numero total de facturas validadas en el periodo seleccionado.",
]
for f in report_functions:
    doc.add_paragraph(f, style='List Bullet')

# --- 3.7 Multi POS ---
add_heading_custom("3.7. Modulo de Multi Punto de Venta", level=2)

doc.add_paragraph(
    "Modulo que extiende las capacidades del POS para negocios con multiples puntos de atencion."
)

add_bold_paragraph("Funciones principales:")
multi_pos = [
    "Configuracion de multiples estaciones: Creacion de terminales de punto de venta, cada una con "
    "nombre, codigo unico y bodega asignada.",

    "Asignacion de bodegas por punto: Cada estacion POS se vincula a una bodega especifica, permitiendo "
    "el descuento de inventario de la bodega correcta segun el punto donde se realice la venta.",

    "Sesiones independientes por punto: Cada cajero puede abrir y cerrar sesion en diferentes puntos "
    "de venta con control financiero independiente.",
]
for f in multi_pos:
    doc.add_paragraph(f, style='List Bullet')

# --- 3.8 Admin ---
add_heading_custom("3.8. Modulo de Administracion y Suscripciones", level=2)

doc.add_paragraph(
    "Modulo para la gestion administrativa del sistema y control de acceso a funcionalidades."
)

add_bold_paragraph("Funciones principales:")
admin_functions = [
    "Perfil de negocio: Configuracion de datos del negocio (nombre, tipo, NIT, direccion, telefono, correo) "
    "para personalizar la experiencia del usuario.",

    "Sistema modular de suscripciones: 7 modulos disponibles (POS, Inventario, Facturacion, "
    "Seguimiento de Clientes, Reportes, Gastos, Multi POS) que pueden activarse independientemente.",

    "Solicitud de suscripcion: Los usuarios pueden solicitar la activacion de modulos indicando "
    "metodo de pago y referencia de pago.",

    "Activacion por administrador: El superusuario revisa y activa las suscripciones desde el panel "
    "de administracion Django, activando automaticamente los modulos en el perfil del usuario.",

    "Control de acceso por modulos: Decorador personalizado @module_required que restringe el acceso "
    "a las vistas segun los modulos activos del usuario.",

    "Panel de administracion: Interfaz de administracion completa basada en Django Admin para la "
    "gestion avanzada de todos los datos del sistema.",

    "Notas Credito: Generacion de notas credito electronicas asociadas a facturas validadas, con "
    "6 conceptos de correccion: Devolucion parcial de bienes, Anulacion de factura, Rebaja o descuento, "
    "Ajuste de precio, Descuento por pronto pago y Descuento por volumen.",
]
for f in admin_functions:
    doc.add_paragraph(f, style='List Bullet')

doc.add_page_break()

# =====================================================================
# 4. ARQUITECTURA TECNICA
# =====================================================================
add_heading_custom("4. ARQUITECTURA TECNICA DEL SISTEMA", level=1)

doc.add_paragraph(
    "El sistema FactuPOS Colombia esta construido siguiendo el patron de arquitectura "
    "Modelo-Vista-Template (MVT) propio del framework Django."
)

add_bold_paragraph("Componentes principales:")

arch_items = [
    "Backend: Python 3.12+ con Django 5.0+, siguiendo las mejores practicas del framework.",
    "Frontend: HTML5, CSS3 con Bootstrap 5, JavaScript vanilla para interacciones AJAX.",
    "Base de datos: SQLite3 para desarrollo y pequenos negocios; compatible con PostgreSQL para produccion.",
    "API REST: Endpoints AJAX para busqueda de productos, busqueda de clientes y creacion rapida de clientes.",
    "Integracion externa: Cliente API personalizado para comunicacion con la plataforma Factus "
    "(facturacion electronica).",
    "Autenticacion: Sistema de autenticacion nativo de Django con sesiones y control de acceso basado en modulos.",
    "Templates: Mas de 40 plantillas HTML con herencia de templates y componentes reutilizables.",
]
for item in arch_items:
    doc.add_paragraph(item, style='List Bullet')

add_bold_paragraph("Estructura del proyecto:")
structure = """facturacion/                    # Directorio raiz del proyecto
    facturacion/                # Configuracion del proyecto Django
        settings.py             # Configuracion principal
        urls.py                 # Enrutamiento raiz
        wsgi.py                 # Servidor WSGI
        asgi.py                 # Servidor ASGI
    pos/                        # Aplicacion principal
        models.py               # 18 modelos de datos
        views.py                # 40+ vistas/controladores
        urls.py                 # 50+ rutas URL
        forms.py                # 13 formularios
        factus_client.py        # Cliente API Factus
        decorators.py           # Decoradores personalizados
        context_processors.py   # Procesadores de contexto
        admin.py                # Configuracion admin
        templates/pos/          # 40+ plantillas HTML
        migrations/             # Migraciones de base de datos
        management/commands/    # Comandos personalizados
    static/                     # Archivos estaticos (CSS, JS, imagenes)
    manage.py                   # Utilidad de linea de comandos Django"""

p = doc.add_paragraph()
run = p.add_run(structure)
run.font.name = 'Consolas'
run.font.size = Pt(8)

doc.add_page_break()

# =====================================================================
# 5. MODELOS DE DATOS
# =====================================================================
add_heading_custom("5. MODELOS DE DATOS", level=1)

doc.add_paragraph(
    "El sistema cuenta con 18 modelos de datos que representan las entidades del negocio:"
)

models_data = [
    ("BusinessProfile", "Perfil de negocio del usuario con configuracion de modulos activos"),
    ("Category", "Categorias de productos"),
    ("Supplier", "Proveedores de productos"),
    ("Customer", "Clientes con soporte para 11 tipos de documento colombiano"),
    ("Product", "Productos con precios, impuestos, stock y codigo de barras"),
    ("Warehouse", "Bodegas/almacenes del negocio"),
    ("ProductStock", "Stock por producto y bodega"),
    ("StockMovement", "Historial de movimientos de inventario"),
    ("POSStation", "Estaciones/terminales de punto de venta"),
    ("POSSession", "Sesiones de caja (apertura y cierre)"),
    ("Invoice", "Facturas electronicas con integracion Factus/DIAN"),
    ("InvoiceItem", "Items/lineas de cada factura"),
    ("CreditNote", "Notas credito electronicas"),
    ("CustomerInteraction", "Interacciones de seguimiento con clientes"),
    ("ExpenseCategory", "Categorias de gastos"),
    ("Expense", "Gastos operativos del negocio"),
    ("ModulePlan", "Planes de modulos disponibles"),
    ("Subscription", "Suscripciones de usuarios a modulos"),
]

table = doc.add_table(rows=len(models_data) + 1, cols=2)
table.style = 'Light Grid Accent 1'
table.rows[0].cells[0].text = "Modelo"
table.rows[0].cells[1].text = "Descripcion"
for paragraph in table.rows[0].cells[0].paragraphs:
    for run in paragraph.runs:
        run.bold = True
for paragraph in table.rows[0].cells[1].paragraphs:
    for run in paragraph.runs:
        run.bold = True

for i, (model, desc) in enumerate(models_data):
    table.rows[i + 1].cells[0].text = model
    table.rows[i + 1].cells[1].text = desc

doc.add_page_break()

# =====================================================================
# 6. INTEGRACION API FACTUS
# =====================================================================
add_heading_custom("6. INTEGRACION CON API DE FACTURACION ELECTRONICA (FACTUS)", level=1)

doc.add_paragraph(
    "El sistema se integra con la plataforma Factus, proveedor tecnologico autorizado por la DIAN "
    "para la emision de documentos electronicos en Colombia. La integracion se realiza a traves "
    "de una API REST con autenticacion OAuth2."
)

add_bold_paragraph("Funcionalidades de la integracion:")
api_functions = [
    "Autenticacion OAuth2: Obtencion y renovacion automatica de tokens de acceso.",
    "Creacion y validacion de facturas electronicas: Envio de datos de factura para validacion ante la DIAN.",
    "Creacion y validacion de notas credito: Emision de notas credito asociadas a facturas.",
    "Descarga de documentos PDF: Obtencion del PDF oficial de la factura en formato DIAN.",
    "Descarga de documentos XML: Obtencion del XML UBL 2.1 de la factura.",
    "Envio de facturas por correo: Despacho automatico de facturas al email del cliente.",
    "Consulta de eventos: Seguimiento de eventos asociados a cada factura.",
    "Consulta de rangos de numeracion: Obtencion de rangos de numeracion autorizados.",
    "Consulta de municipios: Catalogo de municipios colombianos con codigos DIVIPOLE.",
    "Consulta de unidades de medida: Catalogo de unidades de medida estandar.",
    "Consulta de tributos: Catalogo de tributos aplicables a productos.",
]
for f in api_functions:
    doc.add_paragraph(f, style='List Bullet')

doc.add_page_break()

# =====================================================================
# 7. SEGURIDAD
# =====================================================================
add_heading_custom("7. SEGURIDAD DEL SISTEMA", level=1)

security = [
    "Autenticacion obligatoria: Todas las vistas del sistema requieren inicio de sesion, excepto la pagina de login.",
    "Proteccion CSRF: Proteccion contra ataques Cross-Site Request Forgery en todos los formularios.",
    "Control de acceso por modulos: Sistema de permisos basado en modulos activos del usuario.",
    "Proteccion contra Clickjacking: Middleware X-Frame-Options para prevenir ataques de clickjacking.",
    "Manejo seguro de credenciales: Variables de entorno (.env) para almacenamiento de credenciales de API.",
    "Proteccion de datos: Proteccion contra eliminacion accidental mediante relaciones PROTECT en la base de datos.",
    "Privilegios de superusuario: Sistema de roles con superusuario que tiene acceso completo al sistema.",
    "Sesiones seguras: Manejo de sesiones con el middleware de sesiones de Django.",
]
for s in security:
    doc.add_paragraph(s, style='List Bullet')

# =====================================================================
# 8. REQUISITOS TECNICOS
# =====================================================================
add_heading_custom("8. REQUISITOS TECNICOS", level=1)

add_bold_paragraph("Requisitos del servidor:")
server_req = [
    "Python 3.12 o superior",
    "Django 5.0 o superior",
    "Libreria requests 2.31.0 o superior",
    "Libreria python-dotenv 1.0.0 o superior",
    "Sistema operativo: Windows, Linux o macOS",
]
for r in server_req:
    doc.add_paragraph(r, style='List Bullet')

add_bold_paragraph("Requisitos del cliente (usuario final):")
client_req = [
    "Navegador web moderno (Google Chrome, Mozilla Firefox, Microsoft Edge, Safari)",
    "Conexion a internet para la validacion de facturas electronicas ante la DIAN",
    "Resolucion de pantalla minima recomendada: 1024x768 pixeles",
]
for r in client_req:
    doc.add_paragraph(r, style='List Bullet')

doc.add_page_break()

# =====================================================================
# 9. MANUAL DE USUARIO
# =====================================================================
add_heading_custom("9. MANUAL DE USUARIO", level=1)

doc.add_paragraph(
    "A continuacion se presenta el manual de usuario del sistema FactuPOS Colombia, "
    "describiendo paso a paso como utilizar cada una de las funcionalidades."
)

# 9.1 Acceso
add_heading_custom("9.1. Acceso al Sistema", level=2)
doc.add_paragraph(
    "Para acceder al sistema, el usuario debe ingresar a la URL del servidor "
    "(por ejemplo: http://localhost:8008/) desde cualquier navegador web moderno."
)
steps_login = [
    "Se muestra la pantalla de inicio de sesion con los campos 'Usuario' y 'Contrasena'.",
    "Ingrese su nombre de usuario asignado por el administrador.",
    "Ingrese su contrasena.",
    "Haga clic en el boton 'Iniciar Sesion'.",
    "Si las credenciales son correctas, sera redirigido al Dashboard principal.",
    "Si las credenciales son incorrectas, se mostrara un mensaje de error.",
    "Para cerrar sesion, haga clic en el boton 'Cerrar Sesion' en el menu de navegacion.",
]
for i, step in enumerate(steps_login, 1):
    doc.add_paragraph(f"Paso {i}: {step}")

# 9.2 Dashboard
add_heading_custom("9.2. Dashboard Principal", level=2)
doc.add_paragraph(
    "El Dashboard es la pantalla principal del sistema. Muestra un resumen de los indicadores "
    "clave del negocio:"
)
dashboard_items = [
    "Total de ventas del dia: Monto total de facturas emitidas hoy.",
    "Cantidad de facturas del dia: Numero de facturas emitidas hoy.",
    "Total de clientes: Cantidad total de clientes registrados.",
    "Total de productos: Cantidad total de productos en el sistema.",
    "Productos con stock bajo: Lista de los 5 productos con stock por debajo del minimo.",
    "Gastos del mes: Total de gastos registrados en el mes actual.",
    "Ventas del mes: Total de ventas del mes actual.",
    "Ultimas 10 facturas: Lista de las facturas mas recientes.",
]
for item in dashboard_items:
    doc.add_paragraph(item, style='List Bullet')

# 9.3 POS
add_heading_custom("9.3. Uso del Punto de Venta", level=2)

doc.add_paragraph("Para realizar una venta desde el POS, siga estos pasos:")
pos_steps = [
    "Abrir sesion de caja: Vaya a POS > Sesiones > Abrir sesion. Seleccione el punto de venta "
    "y el monto de apertura (efectivo inicial en caja). Haga clic en 'Abrir Sesion'.",

    "Acceder al POS: Navegue a la seccion 'Punto de Venta' desde el menu lateral.",

    "Buscar productos: Utilice la barra de busqueda para encontrar productos por nombre, codigo "
    "o codigo de barras. Los resultados aparecen en tiempo real.",

    "Agregar productos al carrito: Haga clic en el producto deseado para agregarlo al carrito. "
    "Puede modificar la cantidad y aplicar descuentos porcentuales.",

    "Seleccionar cliente: Busque y seleccione el cliente en el campo de busqueda. Si el cliente "
    "no existe, puede crearlo rapidamente con el boton 'Nuevo Cliente'.",

    "Seleccionar metodo de pago: Escoja entre Efectivo, Tarjeta de Credito, Tarjeta de Debito, "
    "Transferencia, Consignacion u Otro.",

    "Confirmar venta: Haga clic en 'Facturar'. El sistema enviara la factura a Factus para "
    "validacion ante la DIAN, descontara el inventario y registrara la venta.",

    "Resultado: Se mostrara un mensaje de confirmacion con el numero de factura asignado. "
    "Puede imprimir, descargar PDF o enviar por correo electronico.",

    "Cerrar sesion de caja: Al finalizar el turno, vaya a POS > Sesiones, seleccione la sesion "
    "abierta y cierre ingresando el monto real en caja. El sistema calculara la diferencia.",
]
for i, step in enumerate(pos_steps, 1):
    doc.add_paragraph(f"Paso {i}: {step}")

# 9.4 Facturas
add_heading_custom("9.4. Gestion de Facturas", level=2)
doc.add_paragraph("Desde el menu 'Facturas' puede:")
invoice_manual = [
    "Ver el listado completo de facturas emitidas.",
    "Filtrar por estado (Pendiente, Validada, Error) o buscar por cliente/numero.",
    "Ver el detalle de cada factura haciendo clic en ella.",
    "Imprimir la factura en formato de impresion optimizado.",
    "Descargar el PDF oficial de la DIAN.",
    "Descargar el XML UBL 2.1.",
    "Enviar la factura por correo electronico al cliente.",
    "Crear una nota credito asociada a una factura validada.",
]
for item in invoice_manual:
    doc.add_paragraph(item, style='List Bullet')

# 9.5 Inventario
add_heading_custom("9.5. Gestion de Inventario", level=2)
doc.add_paragraph("El modulo de inventario permite:")
inv_manual = [
    "Dashboard de inventario: Vea indicadores clave (total productos, stock bajo, agotados, "
    "valor del inventario).",
    "Stock por bodega: Consulte las existencias de cada producto en cada bodega.",
    "Registrar movimientos: Vaya a Inventario > Movimientos > Nuevo para registrar entradas, "
    "salidas, transferencias o ajustes.",
    "Gestionar categorias: Cree y edite categorias desde el menu Categorias.",
    "Gestionar proveedores: Registre proveedores con sus datos de contacto.",
    "Gestionar bodegas: Configure multiples bodegas con designacion de bodega principal.",
]
for item in inv_manual:
    doc.add_paragraph(item, style='List Bullet')

# 9.6 Clientes
add_heading_custom("9.6. Gestion de Clientes", level=2)
doc.add_paragraph("El modulo de clientes permite:")
client_manual = [
    "Ver listado de clientes con busqueda por nombre o numero de identificacion.",
    "Crear nuevo cliente con todos los datos requeridos para facturacion electronica.",
    "Editar datos de clientes existentes.",
    "Ver perfil completo del cliente con historial de compras e interacciones.",
    "Registrar interacciones (llamadas, correos, visitas, WhatsApp, notas, quejas, seguimientos).",
    "Programar fechas de proximo seguimiento.",
]
for item in client_manual:
    doc.add_paragraph(item, style='List Bullet')

# 9.7 Gastos
add_heading_custom("9.7. Gestion de Gastos", level=2)
doc.add_paragraph("Para registrar gastos del negocio:")
expense_manual = [
    "Vaya a Gastos > Nuevo Gasto.",
    "Ingrese la descripcion, seleccione la categoria, ingrese el monto y la fecha.",
    "Seleccione el metodo de pago utilizado.",
    "Opcionalmente agregue un numero de referencia y notas.",
    "Haga clic en 'Guardar'. El gasto aparecera en el listado y se reflejara en los reportes.",
]
for i, step in enumerate(expense_manual, 1):
    doc.add_paragraph(f"Paso {i}: {step}")

# 9.8 Reportes
add_heading_custom("9.8. Reportes y Balance", level=2)
doc.add_paragraph("Para consultar reportes financieros:")
report_manual = [
    "Vaya a Reportes desde el menu lateral.",
    "Seleccione el periodo: Hoy, Esta semana, Este mes o Este ano.",
    "Revise los indicadores: ingresos, gastos, costo de ventas, utilidad bruta y neta.",
    "Consulte el desglose de ventas por metodo de pago.",
    "Revise los gastos por categoria.",
    "Consulte el ranking de productos mas vendidos y mejores clientes.",
]
for i, step in enumerate(report_manual, 1):
    doc.add_paragraph(f"Paso {i}: {step}")

# 9.9 Notas Credito
add_heading_custom("9.9. Notas Credito", level=2)
doc.add_paragraph("Para crear una nota credito:")
nc_manual = [
    "Vaya a Notas Credito > Nueva Nota Credito.",
    "Seleccione la factura validada a la que desea asociar la nota credito.",
    "Seleccione el concepto de correccion (devolucion, anulacion, descuento, etc.).",
    "Agregue una observacion describiendo el motivo.",
    "Haga clic en 'Crear Nota Credito'. El sistema la validara ante la DIAN a traves de Factus.",
    "Puede descargar el PDF y XML de la nota credito desde el listado.",
]
for i, step in enumerate(nc_manual, 1):
    doc.add_paragraph(f"Paso {i}: {step}")

# 9.10 Perfil
add_heading_custom("9.10. Configuracion del Perfil de Negocio", level=2)
doc.add_paragraph("Para configurar los datos de su negocio:")
profile_manual = [
    "Vaya a Perfil desde el menu lateral.",
    "Complete los datos: nombre del negocio, tipo de negocio, NIT, direccion, telefono y correo.",
    "Haga clic en 'Guardar'. Estos datos se utilizan para personalizar su experiencia en el sistema.",
]
for i, step in enumerate(profile_manual, 1):
    doc.add_paragraph(f"Paso {i}: {step}")

# 9.11 Modulos
add_heading_custom("9.11. Modulos y Suscripciones", level=2)
doc.add_paragraph("El sistema funciona con modulos independientes:")
module_manual = [
    "Vaya a Modulos desde el menu lateral para ver los modulos disponibles.",
    "Cada modulo muestra su descripcion y precio mensual.",
    "Para solicitar un modulo, haga clic en 'Suscribirse', seleccione el metodo de pago "
    "e ingrese la referencia de pago.",
    "El administrador revisara su solicitud y activara el modulo.",
    "Puede ver sus suscripciones activas en 'Mis Suscripciones'.",
]
for i, step in enumerate(module_manual, 1):
    doc.add_paragraph(f"Paso {i}: {step}")

doc.add_page_break()

# =====================================================================
# PIE - DECLARACION
# =====================================================================
add_heading_custom("DECLARACION", level=1)

doc.add_paragraph(
    "El presente documento describe de manera detallada las funciones, arquitectura y operacion "
    "del programa de computador denominado 'FactuPOS Colombia - Sistema de Punto de Venta y "
    "Facturacion Electronica', desarrollado como obra original de soporte logico (software)."
)

doc.add_paragraph(
    "Se presenta esta documentacion en cumplimiento de los requisitos establecidos en el "
    "Decreto 1066 de 2015, articulo 2.6.1.3.5, numeral 4, para el registro de la obra ante "
    "la Direccion Nacional de Derecho de Autor de Colombia."
)

doc.add_paragraph("")
doc.add_paragraph("")

# Firma
p = doc.add_paragraph()
p.add_run("_" * 40)
doc.add_paragraph("")
p = doc.add_paragraph()
run = p.add_run("Firma del Autor")
run.bold = True
doc.add_paragraph("Nombre: ________________________________")
doc.add_paragraph("Cedula: ________________________________")
doc.add_paragraph("Fecha: ________________________________")

# Guardar
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'DESCRIPCION_SOFTWARE_DERECHOS_AUTOR.docx')
doc.save(output_path)
print(f"Documento generado exitosamente: {output_path}")
print(f"Total de paginas aproximadas: 15-20")
