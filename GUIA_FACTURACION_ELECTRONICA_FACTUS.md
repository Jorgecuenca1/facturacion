# Guia de Implementacion - Facturacion Electronica con Factus (Colombia)

## Credenciales API Sandbox

```env
FACTUS_API_URL=https://api-sandbox.factus.com.co
FACTUS_CLIENT_ID=a102a00f-ce57-47b5-ad0e-2ae5b130a31c
FACTUS_CLIENT_SECRET=Bgm7860wnEMMKY3X3fG7Pt1FEQkJpPgIxdwMF21B
FACTUS_USERNAME=sandbox@factus.com.co
FACTUS_PASSWORD=sandbox2024%
```

Estas son credenciales de **sandbox** (pruebas). Para produccion se deben solicitar a Factus.

## Dependencias

```
requests>=2.31.0
python-dotenv>=1.0.0
```

---

## 1. Autenticacion OAuth2

Factus usa OAuth2 con grant_type `password`. El token dura 1 hora y se puede refrescar.

### Obtener token

```
POST {FACTUS_API_URL}/oauth/token
Content-Type: application/x-www-form-urlencoded

grant_type=password
client_id={FACTUS_CLIENT_ID}
client_secret={FACTUS_CLIENT_SECRET}
username={FACTUS_USERNAME}
password={FACTUS_PASSWORD}
```

**Respuesta:**
```json
{
    "token_type": "Bearer",
    "expires_in": 3600,
    "access_token": "eyJ0eXAiOi...",
    "refresh_token": "def50200..."
}
```

### Refrescar token

```
POST {FACTUS_API_URL}/oauth/token

grant_type=refresh_token
client_id={FACTUS_CLIENT_ID}
client_secret={FACTUS_CLIENT_SECRET}
refresh_token={REFRESH_TOKEN}
```

### Headers para todas las peticiones

```
Authorization: Bearer {access_token}
Accept: application/json
Content-Type: application/json
```

---

## 2. Crear Factura Electronica

```
POST {FACTUS_API_URL}/v1/bills/validate
```

### Payload completo

```json
{
    "numbering_range_id": 8,
    "reference_code": "REF-UNICO-001",
    "observation": "",
    "payment_form": "1",
    "payment_method_code": "10",
    "customer": {
        "identification_document_id": "3",
        "identification": "123456789",
        "names": "Nombre del Cliente",
        "address": "Calle 1 # 2-68",
        "email": "cliente@email.com",
        "phone": "3001234567",
        "legal_organization_id": "2",
        "tribute_id": "21",
        "municipality_id": "980"
    },
    "items": [
        {
            "code_reference": "PROD-001",
            "name": "Producto o Servicio",
            "quantity": 1,
            "price": 119000,
            "tax_rate": "19.00",
            "discount_rate": 0,
            "unit_measure_id": 70,
            "standard_code_id": 1,
            "is_excluded": 0,
            "tribute_id": 1,
            "withholding_taxes": []
        }
    ]
}
```

### IMPORTANTE sobre el campo `price` de items

**El `price` de cada item DEBE ser el precio CON IVA INCLUIDO.**

Si el usuario ingresa un precio base de $100,000 con IVA 19%:
- `price` = 100,000 * 1.19 = **119,000** (esto se envia a Factus)
- Factus internamente calcula: base = 119,000 / 1.19 = 100,000 y IVA = 19,000

### Calculos para que coincidan con Factus

Para evitar diferencias de redondeo, calcular asi:

```python
from decimal import Decimal

precio_base = Decimal('100000')
tax_rate = Decimal('19')

# 1. Precio con IVA (redondeado a 2 decimales)
price_with_tax = (precio_base * (1 + tax_rate / 100)).quantize(Decimal('0.01'))

# 2. Total linea
line_total = price_with_tax * quantity

# 3. Descuento
discount = (line_total * discount_rate / 100).quantize(Decimal('0.01'))
after_discount = line_total - discount

# 4. Base (igual que Factus)
base = (after_discount / (1 + tax_rate / 100)).quantize(Decimal('0.01'))

# 5. IVA
tax = after_discount - base
```

---

## 3. Tablas de Referencia

### numbering_range_id

Consultar con: `GET /v1/numbering-ranges`

En sandbox el rango de facturacion es tipicamente `8` (puede variar, consultarlo).

### payment_form (Forma de pago)

| Codigo | Descripcion |
|--------|-------------|
| `1`    | Contado     |
| `2`    | Credito     |

### payment_method_code (Metodo de pago)

| Codigo | Descripcion       |
|--------|--------------------|
| `10`   | Efectivo           |
| `42`   | Consignacion       |
| `47`   | Transferencia      |
| `48`   | Tarjeta Credito    |
| `49`   | Tarjeta Debito     |
| `ZZZ`  | Otro               |

### identification_document_id (Tipo documento cliente)

| ID   | Descripcion                           |
|------|---------------------------------------|
| `1`  | Registro civil                        |
| `2`  | Tarjeta de identidad                  |
| `3`  | Cedula de ciudadania                  |
| `4`  | Tarjeta de extranjeria                |
| `5`  | Cedula de extranjeria                 |
| `6`  | NIT                                   |
| `7`  | Pasaporte                             |
| `8`  | Documento de identificacion extranjero|
| `9`  | PEP                                   |
| `10` | NIT otro pais                         |
| `11` | NUIP                                  |

### legal_organization_id (Tipo organizacion)

| ID  | Descripcion      |
|-----|------------------|
| `1` | Persona Juridica |
| `2` | Persona Natural  |

### tribute_id del CLIENTE (Tributo)

| ID   | Descripcion            |
|------|------------------------|
| `21` | No responsable de IVA  |
| `ZA` | IVA                    |
| `ZZ` | No aplica              |

**IMPORTANTE:** NO usar el valor `32` - Factus lo rechaza. Solo estos 3 valores son validos para clientes.

### tribute_id del ITEM/PRODUCTO

| ID | Codigo | Descripcion                   |
|----|--------|-------------------------------|
| 1  | 01     | IVA                           |
| 2  | 02     | IC (Consumo Departamental)    |
| 3  | 03     | ICA                           |
| 4  | 04     | INC (Consumo Nacional)        |

### tax_rate (Tasa de impuesto del item)

| Valor   | Descripcion |
|---------|-------------|
| `0.00`  | Exento 0%   |
| `5.00`  | 5%          |
| `19.00` | 19%         |

### unit_measure_id

Consultar con: `GET /v1/measurement-units`

El valor mas comun es `70` (Unidad).

### municipality_id

Consultar con: `GET /v1/municipalities`

El valor `980` corresponde a Bogota.

### is_excluded

| Valor | Descripcion            |
|-------|------------------------|
| `0`   | NO excluido de IVA     |
| `1`   | Excluido de IVA        |

### standard_code_id

| ID | Descripcion                    |
|----|--------------------------------|
| 1  | Estandar de adopcion del contribuyente |
| 2  | UNSPSC (Naciones Unidas)       |

---

## 4. Respuesta exitosa de Factus

```json
{
    "status": "OK",
    "message": "Solicitud exitosa",
    "data": {
        "bill": {
            "id": 12345,
            "number": "SETP-1234",
            "created_at": "2026-02-10T13:00:00",
            "cufe": "abc123...",
            "qr_image": "base64...",
            "public_url": "https://...",
            "status": 1
        },
        "company": { ... },
        "customer": { ... },
        "establishment": { ... },
        "items": [ ... ],
        "numbering_range": { ... }
    }
}
```

Campos importantes de la respuesta:
- `data.bill.id` - ID interno de Factus
- `data.bill.number` - Numero de factura electronica (ej: "SETP-1234")
- `data.bill.cufe` - Codigo unico de facturacion electronica (DIAN)
- `data.bill.qr_image` - QR en base64 para verificacion DIAN
- `data.bill.status` - 1=validada, 0=pendiente

---

## 5. Otros Endpoints

### Listar facturas
```
GET /v1/bills?page=1&filter[number]=SETP-1234
```

### Ver factura
```
GET /v1/bills/{number}
```

### Descargar PDF
```
GET /v1/bills/download-pdf/{number}
```
Respuesta: JSON con campo `data.pdf` en base64.

### Descargar XML
```
GET /v1/bills/download-xml/{number}
```
Respuesta: JSON con campo `data.xml` en base64.

### Enviar por email
```
POST /v1/bills/{number}/send-email
```

### Eliminar factura (solo si no esta validada)
```
DELETE /v1/bills/{invoice_id}
```

---

## 6. Notas Credito

### Crear nota credito
```
POST /v1/credit-notes/validate
```

### Listar notas credito
```
GET /v1/credit-notes?page=1
```

### Descargar PDF/XML nota credito
```
GET /v1/credit-notes/download-pdf/{number}
GET /v1/credit-notes/download-xml/{number}
```

---

## 7. Datos de Referencia (Endpoints de consulta)

```
GET /v1/numbering-ranges          -> Rangos de numeracion
GET /v1/municipalities            -> Municipios colombianos
GET /v1/measurement-units         -> Unidades de medida
GET /v1/tributes/products         -> Tributos de productos
```

---

## 8. Cliente Python completo (copiar a tu proyecto)

```python
import time
import requests

class FactusClient:
    """Cliente para la API de Factus - Facturacion Electronica Colombia."""

    def __init__(self, base_url, client_id, client_secret, username, password):
        self.base_url = base_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.username = username
        self.password = password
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

    def _refresh_access_token(self):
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

    def _ensure_authenticated(self):
        if not self.access_token or time.time() >= self.token_expires_at:
            if self.refresh_token:
                try:
                    self._refresh_access_token()
                    return
                except Exception:
                    pass
            self.authenticate()

    def _request(self, method, endpoint, **kwargs):
        self._ensure_authenticated()
        url = f"{self.base_url}{endpoint}"
        response = requests.request(method, url, headers=self._get_headers(), **kwargs)
        if response.status_code in (422, 400, 401, 403, 500):
            raise Exception(f"Factus HTTP {response.status_code}: {response.text[:1000]}")
        response.raise_for_status()
        return response

    def create_invoice(self, invoice_data):
        """Crear y validar factura electronica."""
        return self._request('POST', '/v1/bills/validate', json=invoice_data).json()

    def list_invoices(self, filters=None, page=1):
        params = {'page': page}
        if filters:
            for k, v in filters.items():
                params[f'filter[{k}]'] = v
        return self._request('GET', '/v1/bills', params=params).json()

    def get_invoice(self, number):
        return self._request('GET', f'/v1/bills/{number}').json()

    def download_invoice_pdf(self, number):
        return self._request('GET', f'/v1/bills/download-pdf/{number}')

    def download_invoice_xml(self, number):
        return self._request('GET', f'/v1/bills/download-xml/{number}')

    def send_invoice_email(self, number):
        return self._request('POST', f'/v1/bills/{number}/send-email').json()

    def create_credit_note(self, data):
        return self._request('POST', '/v1/credit-notes/validate', json=data).json()

    def get_numbering_ranges(self):
        return self._request('GET', '/v1/numbering-ranges').json()

    def get_municipalities(self, name=None):
        params = {'filter[name]': name} if name else {}
        return self._request('GET', '/v1/municipalities', params=params).json()

    def get_measurement_units(self):
        return self._request('GET', '/v1/measurement-units').json()

    def get_tributes(self):
        return self._request('GET', '/v1/tributes/products').json()
```

---

## 9. Errores comunes

| Error | Causa | Solucion |
|-------|-------|----------|
| `customer.tribute_id es invalido` | Usar valor `32` u otro no valido | Usar solo `21`, `ZA` o `ZZ` |
| `422 Error de validacion` | Payload incorrecto | Revisar response.text para ver detalle |
| `reference_code duplicado` | Ya existe una factura con ese codigo | Generar codigos unicos (UUID) |
| `Diferencia de 1-2 pesos en total` | Redondeo diferente al de Factus | Calcular desde price_with_tax usando misma formula que Factus |
| `401 Unauthorized` | Token expirado | Re-autenticar o refrescar token |

---

## 10. Archivo Postman

El archivo `API Factus.postman_collection.json` incluido tiene ejemplos de todos los endpoints con payloads de ejemplo. Importarlo en Postman y configurar las variables:
- `url_api` = `https://api-sandbox.factus.com.co`
- Autenticarse primero para obtener el Bearer token.
