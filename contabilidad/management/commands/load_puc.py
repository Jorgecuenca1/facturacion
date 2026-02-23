from django.core.management.base import BaseCommand
from contabilidad.models import TipoCuenta, CuentaContable, TipoDiario


class Command(BaseCommand):
    help = 'Carga el Plan Unico de Cuentas (PUC) colombiano y tipos de diario iniciales'

    def handle(self, *args, **options):
        self.stdout.write('Cargando Plan Unico de Cuentas (PUC)...')

        # === TIPOS DE CUENTA ===
        tipos_cuenta = [
            ('1', 'Activo', 'activo', 'debito'),
            ('2', 'Pasivo', 'pasivo', 'credito'),
            ('3', 'Patrimonio', 'patrimonio', 'credito'),
            ('4', 'Ingresos', 'ingreso', 'credito'),
            ('5', 'Gastos', 'gasto', 'debito'),
            ('6', 'Costos de Ventas', 'costo', 'debito'),
        ]

        tipos_map = {}
        for codigo, nombre, tipo, naturaleza in tipos_cuenta:
            obj, created = TipoCuenta.objects.get_or_create(
                codigo=codigo,
                defaults={'nombre': nombre, 'tipo': tipo, 'naturaleza': naturaleza}
            )
            tipos_map[codigo] = obj
            if created:
                self.stdout.write(f'  Tipo de cuenta creado: {codigo} - {nombre}')

        # === CUENTAS CONTABLES ===
        # Formato: (codigo, nombre, tipo_cuenta_codigo)
        cuentas_data = [
            # 1 - ACTIVOS
            ('1', 'ACTIVO', '1'),
            ('11', 'Disponible', '1'),
            ('1105', 'Caja', '1'),
            ('110505', 'Caja general', '1'),
            ('1110', 'Bancos', '1'),
            ('111005', 'Bancos nacionales', '1'),
            ('12', 'Inversiones', '1'),
            ('13', 'Deudores', '1'),
            ('1305', 'Clientes', '1'),
            ('130505', 'Clientes nacionales', '1'),
            ('14', 'Inventarios', '1'),
            ('1435', 'Mercancias no fabricadas por la empresa', '1'),
            ('143505', 'Mercancias no fabricadas por la empresa', '1'),
            ('15', 'Propiedad planta y equipo', '1'),
            ('1520', 'Maquinaria y equipo', '1'),
            ('1524', 'Equipo de oficina', '1'),
            ('1528', 'Equipo de computacion y comunicacion', '1'),

            # 2 - PASIVOS
            ('2', 'PASIVO', '2'),
            ('21', 'Obligaciones financieras', '2'),
            ('22', 'Proveedores', '2'),
            ('2205', 'Proveedores nacionales', '2'),
            ('220505', 'Proveedores nacionales', '2'),
            ('23', 'Cuentas por pagar', '2'),
            ('2335', 'Costos y gastos por pagar', '2'),
            ('24', 'Impuestos gravamenes y tasas', '2'),
            ('2404', 'Renta y complementarios', '2'),
            ('2408', 'Impuesto sobre las ventas por pagar', '2'),
            ('240805', 'IVA por pagar', '2'),
            ('25', 'Obligaciones laborales', '2'),
            ('2505', 'Salarios por pagar', '2'),
            ('2510', 'Cesantias consolidadas', '2'),
            ('2515', 'Intereses sobre cesantias', '2'),
            ('2520', 'Prima de servicios', '2'),
            ('2525', 'Vacaciones consolidadas', '2'),

            # 3 - PATRIMONIO
            ('3', 'PATRIMONIO', '3'),
            ('31', 'Capital social', '3'),
            ('3105', 'Capital suscrito y pagado', '3'),
            ('33', 'Reservas', '3'),
            ('36', 'Resultados del ejercicio', '3'),
            ('3605', 'Utilidad del ejercicio', '3'),
            ('3610', 'Perdida del ejercicio', '3'),
            ('37', 'Resultados de ejercicios anteriores', '3'),

            # 4 - INGRESOS
            ('4', 'INGRESOS', '4'),
            ('41', 'Operacionales', '4'),
            ('4135', 'Comercio al por mayor y al por menor', '4'),
            ('413505', 'Venta de mercancias', '4'),
            ('42', 'No operacionales', '4'),
            ('4210', 'Financieros', '4'),

            # 5 - GASTOS
            ('5', 'GASTOS', '5'),
            ('51', 'Operacionales de administracion', '5'),
            ('5105', 'Gastos de personal', '5'),
            ('510506', 'Sueldos', '5'),
            ('510515', 'Horas extras recargo nocturno y festivo', '5'),
            ('510527', 'Auxilio de transporte', '5'),
            ('510530', 'Cesantias', '5'),
            ('510533', 'Intereses sobre cesantias', '5'),
            ('510536', 'Prima de servicios', '5'),
            ('510539', 'Vacaciones', '5'),
            ('5110', 'Honorarios', '5'),
            ('5115', 'Impuestos', '5'),
            ('5120', 'Arrendamientos', '5'),
            ('5125', 'Contribuciones y afiliaciones', '5'),
            ('5130', 'Seguros', '5'),
            ('5135', 'Servicios', '5'),
            ('513505', 'Aseo y vigilancia', '5'),
            ('513510', 'Acueducto y alcantarillado', '5'),
            ('513515', 'Energia electrica', '5'),
            ('513520', 'Telefono', '5'),
            ('5140', 'Gastos legales', '5'),
            ('5145', 'Mantenimiento y reparaciones', '5'),
            ('5150', 'Adecuacion e instalacion', '5'),
            ('5155', 'Gastos de viaje', '5'),
            ('5195', 'Diversos', '5'),
            ('519505', 'Elementos de aseo y cafeteria', '5'),
            ('519510', 'Utiles papeleria y fotocopias', '5'),
            ('52', 'Operacionales de ventas', '5'),

            # 6 - COSTOS
            ('6', 'COSTOS DE VENTAS', '6'),
            ('61', 'Costo de ventas y de prestacion de servicios', '6'),
            ('6135', 'Comercio al por mayor y al por menor', '6'),
            ('613505', 'Costo de mercancias vendidas', '6'),
        ]

        # Determinar nivel segun longitud del codigo
        def get_nivel(codigo):
            code_len = len(codigo)
            if code_len <= 1:
                return 1
            elif code_len <= 2:
                return 2
            elif code_len <= 4:
                return 3
            elif code_len <= 6:
                return 4
            else:
                return 5

        # Determinar si es cuenta de detalle (hoja del arbol)
        codigos = [c[0] for c in cuentas_data]

        def es_detalle(codigo):
            """Una cuenta es detalle si no tiene subcuentas."""
            for c in codigos:
                if c != codigo and c.startswith(codigo):
                    return False
            return True

        # Crear cuentas en orden (padres primero)
        cuentas_creadas = {}
        for codigo, nombre, tipo_codigo in cuentas_data:
            tipo_cuenta = tipos_map[tipo_codigo]
            nivel = get_nivel(codigo)
            detalle = es_detalle(codigo)

            # Buscar padre
            padre = None
            if len(codigo) > 1:
                # Intentar encontrar padre con codigos progresivamente mas cortos
                for i in range(len(codigo) - 1, 0, -1):
                    parent_code = codigo[:i]
                    if parent_code in cuentas_creadas:
                        padre = cuentas_creadas[parent_code]
                        break

            obj, created = CuentaContable.objects.get_or_create(
                codigo=codigo,
                defaults={
                    'nombre': nombre,
                    'tipo_cuenta': tipo_cuenta,
                    'padre': padre,
                    'nivel': nivel,
                    'es_detalle': detalle,
                    'activa': True,
                }
            )
            cuentas_creadas[codigo] = obj
            if created:
                self.stdout.write(f'  {"  " * (nivel - 1)}{codigo} {nombre} (nivel={nivel}, detalle={detalle})')

        self.stdout.write(self.style.SUCCESS(
            f'\nSe procesaron {len(cuentas_data)} cuentas contables.'
        ))

        # === TIPOS DE DIARIO ===
        diarios = [
            ('VT', 'Ventas', 'VT'),
            ('CM', 'Compras', 'CM'),
            ('BN', 'Bancos', 'BN'),
            ('CG', 'General', 'CG'),
            ('NM', 'Nomina', 'NM'),
        ]

        for codigo, nombre, prefijo in diarios:
            obj, created = TipoDiario.objects.get_or_create(
                codigo=codigo,
                defaults={
                    'nombre': nombre,
                    'prefijo_secuencia': prefijo,
                    'siguiente_numero': 1,
                }
            )
            if created:
                self.stdout.write(f'  Tipo de diario creado: {codigo} - {nombre}')

        self.stdout.write(self.style.SUCCESS('\nPUC cargado exitosamente.'))
