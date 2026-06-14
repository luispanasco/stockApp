"""
Stock Service — queries the SOAP web service for live stock per warehouse.
Adapted from the original stock_service.py to read config from settings.
"""
import time
import logging
from typing import Any

import requests
import xmltodict

from ..config import settings

logger = logging.getLogger(__name__)


class StockService:
    def __init__(self):
        self.url = settings.stock_service_url
        self.timeout = settings.stock_timeout / 1000          # -> seconds
        self.max_retries = settings.stock_max_retries
        self.retry_delay = settings.stock_retry_delay / 1000  # -> seconds

    def _request_with_retry(self, request_fn, codigo):
        last_error = None
        for attempt in range(1, self.max_retries + 1):
            try:
                return request_fn()
            except Exception as error:
                last_error = error
                is_timeout = (
                    isinstance(error, (requests.exceptions.Timeout,
                                       requests.exceptions.ConnectTimeout))
                    or "timeout" in str(error).lower()
                )
                if is_timeout and attempt < self.max_retries:
                    delay = self.retry_delay * attempt
                    logger.warning("Stock timeout for %s, retrying in %ss", codigo, delay)
                    time.sleep(delay)
                    continue
                break
        raise last_error

    def _soap_call(self, servidor: str, codigo: str):
        envelope = f"""<?xml version="1.0" encoding="utf-8"?>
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
        return requests.post(
            self.url,
            data=envelope.encode("utf-8"),
            headers={
                "Content-Type": "text/xml; charset=utf-8",
                "SOAPAction": '"http://tempuri.org/Buscar"',
            },
            timeout=self.timeout,
        )

    def buscar_stock(self, servidor: str, codigo: str) -> dict[str, Any]:
        try:
            result = self._request_with_retry(
                lambda: self._soap_call(servidor, codigo), codigo
            )
            parsed = xmltodict.parse(
                result.text,
                process_namespaces=True,
                namespaces={
                    "http://schemas.xmlsoap.org/soap/envelope/": None,
                    "http://tempuri.org/": None,
                },
            )
            envelope = parsed.get("soap:Envelope") or parsed.get("Envelope")
            body = envelope.get("soap:Body") or envelope.get("Body")
            buscar_result = body.get("BuscarResponse", {}).get("BuscarResult", {})

            productos = buscar_result.get("Producto", [])
            if isinstance(productos, dict):
                productos = [productos]
            elif productos is None:
                productos = []
            producto = productos[0] if productos else None

            def f(key):
                return float(producto.get(key, 0)) if producto else 0.0

            stock_nami = f("StockNami")
            stock_clima = f("StockClima")
            stock_sircal = f("StockSircal")
            stock_lafelor = f("StockLafelor")
            stock_alodenar = f("StockAlodenar")
            total = stock_nami + stock_clima + stock_sircal + stock_lafelor + stock_alodenar

            return {
                "count": 1 if total > 0 else 0,
                "stockNami": stock_nami,
                "stockClima": stock_clima,
                "stockSircal": stock_sircal,
                "stockLafelor": stock_lafelor,
                "stockAlodenar": stock_alodenar,
                "total": total,
                "descripcion": producto.get("Descripcion", "") if producto else "",
                "precioLista": f("PrecioLista"),
                "precioCosto": f("PrecioCosto"),
            }

        except requests.exceptions.Timeout:
            logger.error("Persistent timeout for %s — returning zero stock", codigo)
            return {
                "count": 0, "stockNami": 0, "stockClima": 0, "stockSircal": 0,
                "stockLafelor": 0, "stockAlodenar": 0, "total": 0,
                "descripcion": "", "precioLista": 0, "precioCosto": 0,
                "timeout": True,
            }


stock_service = StockService()
