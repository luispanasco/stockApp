"""
Stock Service
Handles stock queries to SOAP web service
"""
import requests
import xmltodict
import os
from dotenv import load_dotenv
import time
from typing import Dict, Any

# Cargar variables de entorno
load_dotenv()


class StockService:
    def __init__(self):
        """Inicializa el servicio de stock SOAP"""
        # URL del servicio web SOAP de stock
        self.stock_wsdl_url = os.getenv('STOCK_SERVICE_URL', 'https://api-stk.nami.com.uy/ServicioStk.asmx')
        self.is_service_available = False

        # Configuración de timeouts y reintentos
        self.timeout_config = {
            'timeout': int(os.getenv('STOCK_TIMEOUT', '30000')) / 1000,  # Convertir a segundos
            'max_retries': int(os.getenv('STOCK_MAX_RETRIES', '3')),
            'retry_delay': int(os.getenv('STOCK_RETRY_DELAY', '3000')) / 1000  # Convertir a segundos
        }

    def make_stock_request_with_retry(self, request_fn, codigo, max_retries=None):
        """Método auxiliar para hacer requests con retry"""
        if max_retries is None:
            max_retries = self.timeout_config['max_retries']

        last_error = None

        for attempt in range(1, max_retries + 1):
            try:
                print(f"🔄 Consultando stock - Intento {attempt}/{max_retries} para código: {codigo}")
                return request_fn()
            except Exception as error:
                last_error = error

                # Verificar si es un error de timeout
                is_timeout = (
                    isinstance(error, requests.exceptions.Timeout) or
                    isinstance(error, requests.exceptions.ConnectTimeout) or
                    'timeout' in str(error).lower()
                )

                if is_timeout and attempt < max_retries:
                    delay = self.timeout_config['retry_delay'] * attempt
                    print(f"⏳ Timeout en consulta de stock, reintentando en {delay}s...")
                    time.sleep(delay)
                    continue

                # Si no es un error de timeout o ya agotamos los reintentos
                break

        raise last_error

    def buscar_stock(self, servidor: str, codigo: str) -> Dict[str, Any]:
        """Busca stock para un código específico en un servidor"""
        try:
            print(f"📦 Consultando stock para código: {codigo} en servidor: {servidor}")

            result = self.make_stock_request_with_retry(
                lambda: self._hacer_consulta_soap(servidor, codigo),
                codigo
            )

            # Parsear respuesta XML
            parsed_result = xmltodict.parse(
                result.text,
                process_namespaces=True,
                namespaces={
                    'http://schemas.xmlsoap.org/soap/envelope/': None,
                    'http://tempuri.org/': None
                }
            )

            # Extraer datos del resultado SOAP
            envelope = parsed_result.get('soap:Envelope') or parsed_result.get('Envelope')
            body = envelope.get('soap:Body') or envelope.get('Body')
            buscar_response = body.get('BuscarResponse', {})
            buscar_result = buscar_response.get('BuscarResult', {})

            # El resultado es un array de productos
            productos = buscar_result.get('Producto', [])

            # Convertir a array si es un solo objeto
            if isinstance(productos, dict):
                productos = [productos]
            elif productos is None:
                productos = []

            # Si hay productos, tomar el primero (que debería coincidir con el código buscado)
            producto = productos[0] if len(productos) > 0 else None

            stock_nami = float(producto.get('StockNami', 0)) if producto else 0
            stock_clima = float(producto.get('StockClima', 0)) if producto else 0
            stock_sircal = float(producto.get('StockSircal', 0)) if producto else 0
            stock_lafelor = float(producto.get('StockLafelor', 0)) if producto else 0
            stock_alodenar = float(producto.get('StockAlodenar', 0)) if producto else 0
            total = stock_nami + stock_clima + stock_sircal + stock_lafelor + stock_alodenar

            stock_result = {
                'count': 1 if total > 0 else 0,
                'stockNami': stock_nami,
                'stockClima': stock_clima,
                'stockSircal': stock_sircal,
                'stockLafelor': stock_lafelor,
                'stockAlodenar': stock_alodenar,
                'total': total,
                'descripcion': producto.get('Descripcion', '') if producto else '',
                'precioLista': float(producto.get('PrecioLista', 0)) if producto else 0,
                'precioCosto': float(producto.get('PrecioCosto', 0)) if producto else 0
            }

            if total > 0:
                print(f"📊 Stock para {codigo} - Nami: {stock_nami}, Clima: {stock_clima}, "
                      f"Sircal: {stock_sircal}, Lafelor: {stock_lafelor}, Alodenar: {stock_alodenar}, "
                      f"Total: {total}")
            else:
                print(f"📦 No hay stock disponible para el código {codigo}")

            return stock_result

        except requests.exceptions.Timeout as error:
            print(f"❌ Error consultando stock (timeout): {error}")
            # En caso de timeout persistente, retornar stock 0
            print(f"⚠️ Usando stock 0 para código {codigo} debido a timeout del servicio")
            return {
                'count': 0,
                'stockNami': 0,
                'stockClima': 0,
                'stockSircal': 0,
                'stockLafelor': 0,
                'stockAlodenar': 0,
                'total': 0,
                'descripcion': '',
                'precioLista': 0,
                'precioCosto': 0,
                'timeout': True  # Indicador de que fue un timeout
            }
        except Exception as error:
            print(f"❌ Error consultando stock: {error}")
            raise error

    def _hacer_consulta_soap(self, servidor: str, codigo: str):
        """Realiza la consulta SOAP al servicio de stock"""
        # Construcción del envelope SOAP
        soap_envelope = f"""<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
               xmlns:xsd="http://www.w3.org/2001/XMLSchema"
               xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <Buscar xmlns="http://tempuri.org/">
      <c>{servidor}</c>
      <co>{codigo}</co>
    </Buscar>
  </soap:Body>
</soap:Envelope>"""

        # Realizar llamada HTTP POST al servicio SOAP
        response = requests.post(
            self.stock_wsdl_url,
            data=soap_envelope.encode('utf-8'),
            headers={
                'Content-Type': 'text/xml; charset=utf-8',
                'SOAPAction': '"http://tempuri.org/Buscar"'
            },
            timeout=self.timeout_config['timeout']
        )

        return response

    def test_connection(self):
        """Método para probar la conexión al servicio"""
        try:
            print('🔍 Probando conexión al servicio de stock...')

            # Probar con un código de ejemplo
            result = self.buscar_stock("lindo4", "AAC01")

            print('✅ Conexión al servicio de stock exitosa')
            return {
                'success': True,
                'message': 'Conexión exitosa al servicio de stock',
                'testResult': result
            }
        except Exception as error:
            print(f'❌ Error conectando al servicio de stock: {error}')
            return {
                'success': False,
                'message': str(error)
            }
