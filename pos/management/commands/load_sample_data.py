from django.core.management.base import BaseCommand
from pos.models import Customer, Product


class Command(BaseCommand):
    help = 'Carga datos de prueba para el POS'

    def handle(self, *args, **options):
        # Crear cliente de prueba
        customer, created = Customer.objects.get_or_create(
            identification='123456789',
            defaults={
                'identification_document_id': '3',
                'names': 'Alan Turing',
                'email': 'alanturing@enigmasas.com',
                'phone': '1234567890',
                'address': 'calle 1 # 2-68',
                'legal_organization_id': '2',
                'tribute_id': '21',
                'municipality_id': 980,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Cliente creado: {customer}'))

        customer2, created = Customer.objects.get_or_create(
            identification='987654321',
            defaults={
                'identification_document_id': '3',
                'names': 'Grace Hopper',
                'email': 'grace@cobol.com',
                'phone': '3001234567',
                'address': 'Cra 15 # 100-50',
                'legal_organization_id': '2',
                'tribute_id': '21',
                'municipality_id': 980,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Cliente creado: {customer2}'))

        # Crear productos de prueba
        products = [
            {'code_reference': 'PROD001', 'name': 'Hamburguesa Clásica', 'price': 25000, 'tax_rate': '19.00'},
            {'code_reference': 'PROD002', 'name': 'Pizza Margarita', 'price': 35000, 'tax_rate': '19.00'},
            {'code_reference': 'PROD003', 'name': 'Coca-Cola 600ml', 'price': 5000, 'tax_rate': '19.00'},
            {'code_reference': 'PROD004', 'name': 'Agua Mineral 600ml', 'price': 3000, 'tax_rate': '0.00'},
            {'code_reference': 'PROD005', 'name': 'Ensalada César', 'price': 22000, 'tax_rate': '19.00'},
            {'code_reference': 'PROD006', 'name': 'Café Americano', 'price': 6000, 'tax_rate': '19.00'},
            {'code_reference': 'PROD007', 'name': 'Postre Brownie', 'price': 12000, 'tax_rate': '19.00'},
            {'code_reference': 'PROD008', 'name': 'Servicio de Consultoría (hora)', 'price': 150000, 'tax_rate': '19.00'},
            {'code_reference': 'PROD009', 'name': 'Licencia de Software Mensual', 'price': 89000, 'tax_rate': '19.00'},
            {'code_reference': 'PROD010', 'name': 'Mantenimiento Preventivo', 'price': 200000, 'tax_rate': '19.00'},
        ]

        for p in products:
            product, created = Product.objects.get_or_create(
                code_reference=p['code_reference'],
                defaults={
                    'name': p['name'],
                    'price': p['price'],
                    'tax_rate': p['tax_rate'],
                    'unit_measure_id': 70,
                    'standard_code_id': 1,
                    'tribute_id': 1,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Producto creado: {product}'))

        self.stdout.write(self.style.SUCCESS('Datos de prueba cargados exitosamente'))
