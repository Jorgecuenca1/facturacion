from django.core.management.base import BaseCommand
from nomina.models import ConceptoNomina


class Command(BaseCommand):
    help = 'Crea los conceptos de nomina por defecto para Colombia'

    def handle(self, *args, **options):
        conceptos = [
            {
                'codigo': 'DEV001',
                'nombre': 'Salario Basico',
                'tipo': 'devengado',
                'es_porcentaje': False,
                'valor_defecto': 0,
                'porcentaje_defecto': 0,
                'obligatorio': True,
            },
            {
                'codigo': 'DEV002',
                'nombre': 'Auxilio de Transporte',
                'tipo': 'devengado',
                'es_porcentaje': False,
                'valor_defecto': 162000,
                'porcentaje_defecto': 0,
                'obligatorio': False,
            },
            {
                'codigo': 'DEV003',
                'nombre': 'Horas Extras',
                'tipo': 'devengado',
                'es_porcentaje': False,
                'valor_defecto': 0,
                'porcentaje_defecto': 0,
                'obligatorio': False,
            },
            {
                'codigo': 'DED001',
                'nombre': 'Salud Empleado',
                'tipo': 'deduccion',
                'es_porcentaje': True,
                'valor_defecto': 0,
                'porcentaje_defecto': 4,
                'obligatorio': True,
            },
            {
                'codigo': 'DED002',
                'nombre': 'Pension Empleado',
                'tipo': 'deduccion',
                'es_porcentaje': True,
                'valor_defecto': 0,
                'porcentaje_defecto': 4,
                'obligatorio': True,
            },
            {
                'codigo': 'DED003',
                'nombre': 'Fondo de Solidaridad Pensional',
                'tipo': 'deduccion',
                'es_porcentaje': True,
                'valor_defecto': 0,
                'porcentaje_defecto': 1,
                'obligatorio': False,
            },
            {
                'codigo': 'APO001',
                'nombre': 'Salud Patronal',
                'tipo': 'aporte',
                'es_porcentaje': True,
                'valor_defecto': 0,
                'porcentaje_defecto': 8.5,
                'obligatorio': False,
            },
            {
                'codigo': 'APO002',
                'nombre': 'Pension Patronal',
                'tipo': 'aporte',
                'es_porcentaje': True,
                'valor_defecto': 0,
                'porcentaje_defecto': 12,
                'obligatorio': False,
            },
            {
                'codigo': 'APO003',
                'nombre': 'ARL',
                'tipo': 'aporte',
                'es_porcentaje': True,
                'valor_defecto': 0,
                'porcentaje_defecto': 0.522,
                'obligatorio': False,
            },
            {
                'codigo': 'APO004',
                'nombre': 'Caja de Compensacion Familiar',
                'tipo': 'aporte',
                'es_porcentaje': True,
                'valor_defecto': 0,
                'porcentaje_defecto': 4,
                'obligatorio': False,
            },
            {
                'codigo': 'APO005',
                'nombre': 'ICBF',
                'tipo': 'aporte',
                'es_porcentaje': True,
                'valor_defecto': 0,
                'porcentaje_defecto': 3,
                'obligatorio': False,
            },
            {
                'codigo': 'APO006',
                'nombre': 'SENA',
                'tipo': 'aporte',
                'es_porcentaje': True,
                'valor_defecto': 0,
                'porcentaje_defecto': 2,
                'obligatorio': False,
            },
        ]

        created_count = 0
        updated_count = 0

        for data in conceptos:
            obj, created = ConceptoNomina.objects.update_or_create(
                codigo=data['codigo'],
                defaults=data,
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'  Creado: {data["codigo"]} - {data["nombre"]}'))
            else:
                updated_count += 1
                self.stdout.write(self.style.WARNING(f'  Actualizado: {data["codigo"]} - {data["nombre"]}'))

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS(
            f'Proceso completado: {created_count} creados, {updated_count} actualizados.'
        ))
