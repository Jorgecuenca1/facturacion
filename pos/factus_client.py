import time
import requests
from django.conf import settings


class FactusClient:
    """Cliente para la API de Factus - Facturación Electrónica Colombia."""

    def __init__(self):
        self.base_url = settings.FACTUS_API_URL
        self.client_id = settings.FACTUS_CLIENT_ID
        self.client_secret = settings.FACTUS_CLIENT_SECRET
        self.username = settings.FACTUS_USERNAME
        self.password = settings.FACTUS_PASSWORD
        self.access_token = None
        self.refresh_token = None
        self.token_expires_at = 0

    def _get_headers(self):
        return {
            'Authorization': f'Bearer {self.access_token}',
            'Accept': 'application/json',
            'Content-Type': 'application/json',
        }

    def authenticate(self):
        """Obtener token de acceso OAuth2."""
        url = f"{self.base_url}/oauth/token"
        data = {
            'grant_type': 'password',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'username': self.username,
            'password': self.password,
        }
        response = requests.post(url, data=data, headers={'Accept': 'application/json'})
        response.raise_for_status()
        token_data = response.json()
        self.access_token = token_data['access_token']
        self.refresh_token = token_data['refresh_token']
        self.token_expires_at = time.time() + token_data.get('expires_in', 600) - 60
        return token_data

    def _refresh_access_token(self):
        """Refrescar el token de acceso usando refresh_token."""
        url = f"{self.base_url}/oauth/token"
        data = {
            'grant_type': 'refresh_token',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'refresh_token': self.refresh_token,
        }
        response = requests.post(url, data=data, headers={'Accept': 'application/json'})
        response.raise_for_status()
        token_data = response.json()
        self.access_token = token_data['access_token']
        self.refresh_token = token_data['refresh_token']
        self.token_expires_at = time.time() + token_data.get('expires_in', 3600) - 60
        return token_data

    def _ensure_authenticated(self):
        """Asegurar que el token está vigente."""
        if not self.access_token or time.time() >= self.token_expires_at:
            if self.refresh_token:
                try:
                    self._refresh_access_token()
                    return
                except Exception:
                    pass
            self.authenticate()

    def _request(self, method, endpoint, **kwargs):
        """Realizar una petición autenticada a la API."""
        self._ensure_authenticated()
        url = f"{self.base_url}{endpoint}"
        response = requests.request(method, url, headers=self._get_headers(), **kwargs)
        if response.status_code in (422, 400, 401, 403, 500):
            raise Exception(f"Factus HTTP {response.status_code}: {response.text[:1000]}")
        response.raise_for_status()
        return response

    # === FACTURAS ===

    def create_invoice(self, invoice_data):
        """Crear y validar una factura electrónica."""
        response = self._request('POST', '/v1/bills/validate', json=invoice_data)
        return response.json()

    def list_invoices(self, filters=None, page=1):
        """Listar facturas con filtros opcionales."""
        params = {'page': page}
        if filters:
            for key, value in filters.items():
                params[f'filter[{key}]'] = value
        response = self._request('GET', '/v1/bills', params=params)
        return response.json()

    def get_invoice(self, number):
        """Ver detalle de una factura."""
        response = self._request('GET', f'/v1/bills/{number}')
        return response.json()

    def download_invoice_pdf(self, number):
        """Descargar PDF de una factura."""
        response = self._request('GET', f'/v1/bills/download-pdf/{number}')
        return response

    def download_invoice_xml(self, number):
        """Descargar XML de una factura."""
        response = self._request('GET', f'/v1/bills/download-xml/{number}')
        return response

    def delete_invoice(self, invoice_id):
        """Eliminar factura no validada."""
        response = self._request('DELETE', f'/v1/bills/{invoice_id}')
        return response.json()

    def send_invoice_email(self, number):
        """Enviar factura por correo electrónico."""
        response = self._request('POST', f'/v1/bills/{number}/send-email')
        return response.json()

    def get_invoice_events(self, number):
        """Obtener eventos de una factura."""
        response = self._request('GET', f'/v1/bills/{number}/events')
        return response.json()

    # === NOTAS CRÉDITO ===

    def create_credit_note(self, credit_note_data):
        """Crear y validar una nota crédito."""
        response = self._request('POST', '/v1/credit-notes/validate', json=credit_note_data)
        return response.json()

    def list_credit_notes(self, filters=None, page=1):
        """Listar notas crédito."""
        params = {'page': page}
        if filters:
            for key, value in filters.items():
                params[f'filter[{key}]'] = value
        response = self._request('GET', '/v1/credit-notes', params=params)
        return response.json()

    def get_credit_note(self, number):
        """Ver detalle de una nota crédito."""
        response = self._request('GET', f'/v1/credit-notes/{number}')
        return response.json()

    def download_credit_note_pdf(self, number):
        """Descargar PDF de nota crédito."""
        response = self._request('GET', f'/v1/credit-notes/download-pdf/{number}')
        return response

    def download_credit_note_xml(self, number):
        """Descargar XML de nota crédito."""
        response = self._request('GET', f'/v1/credit-notes/download-xml/{number}')
        return response

    def delete_credit_note(self, credit_note_id):
        """Eliminar nota crédito no validada."""
        response = self._request('DELETE', f'/v1/credit-notes/{credit_note_id}')
        return response.json()

    # === DATOS DE REFERENCIA ===

    def get_numbering_ranges(self):
        """Obtener rangos de numeración."""
        response = self._request('GET', '/v1/numbering-ranges')
        return response.json()

    def get_municipalities(self, name=None):
        """Obtener municipios."""
        params = {}
        if name:
            params['filter[name]'] = name
        response = self._request('GET', '/v1/municipalities', params=params)
        return response.json()

    def get_measurement_units(self, name=None):
        """Obtener unidades de medida."""
        params = {}
        if name:
            params['filter[name]'] = name
        response = self._request('GET', '/v1/measurement-units', params=params)
        return response.json()

    def get_tributes(self):
        """Obtener tributos de productos."""
        response = self._request('GET', '/v1/tributes/products')
        return response.json()


# Instancia global del cliente
factus_client = FactusClient()
