"""
Cliente para ejecutar peticiones a APIs REST configuradas (Fase 5).
Manejo de autenticación, timeouts y normalización de respuestas.
"""
import json
from typing import Any, Optional
from urllib.parse import urljoin, urlencode

import requests

from .models import APIConnection, AUTH_NONE, AUTH_BEARER, AUTH_BASIC, AUTH_API_KEY_HEADER


def _build_headers(conn: APIConnection) -> dict:
    """Construye las cabeceras según el método de autenticación."""
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    creds = conn.get_credentials()
    if not creds and conn.auth_method != AUTH_NONE:
        return headers
    if conn.auth_method == AUTH_BEARER:
        headers["Authorization"] = f"Bearer {creds.strip()}"
    elif conn.auth_method == AUTH_BASIC:
        import base64
        b64 = base64.b64encode(creds.encode()).decode()
        headers["Authorization"] = f"Basic {b64}"
    elif conn.auth_method == AUTH_API_KEY_HEADER and conn.auth_header_name:
        headers[conn.auth_header_name.strip()] = creds.strip()
    return headers


def call_api(
    connection_id: int,
    path: str,
    method: str = "GET",
    params: Optional[dict] = None,
    body: Optional[dict] = None,
) -> dict:
    """
    Ejecuta una petición a la API configurada.
    path: ruta relativa al base_url (con o sin leading slash).
    params: query string (se fusionan con default_params de la conexión).
    body: cuerpo JSON para POST/PUT/PATCH (opcional).
    Devuelve {"success": True, "data": ...} o {"success": False, "error": "..."}.
    """
    try:
        conn = APIConnection.objects.get(pk=connection_id, is_active=True)
    except APIConnection.DoesNotExist:
        return {"success": False, "error": f"No existe una conexión API activa con id {connection_id}."}

    path = path.strip().lstrip("/")
    url = urljoin(conn.base_url.rstrip("/") + "/", path)
    merged_params = {**(conn.default_params or {}), **(params or {})}
    if merged_params:
        url += ("&" if "?" in url else "?") + urlencode(merged_params)
    headers = _build_headers(conn)
    timeout = conn.timeout_seconds or 30

    try:
        if method.upper() == "GET":
            resp = requests.get(url, headers=headers, timeout=timeout)
        elif method.upper() == "POST":
            resp = requests.post(url, headers=headers, json=body, timeout=timeout)
        elif method.upper() == "PUT":
            resp = requests.put(url, headers=headers, json=body, timeout=timeout)
        elif method.upper() == "PATCH":
            resp = requests.patch(url, headers=headers, json=body, timeout=timeout)
        elif method.upper() == "DELETE":
            resp = requests.delete(url, headers=headers, timeout=timeout)
        else:
            return {"success": False, "error": f"Método HTTP no soportado: {method}"}

        resp.raise_for_status()
        if not resp.content:
            return {"success": True, "data": None}
        try:
            data = resp.json()
        except ValueError:
            data = resp.text
        return {"success": True, "data": data, "status_code": resp.status_code}
    except requests.exceptions.Timeout:
        return {"success": False, "error": f"Timeout tras {timeout} segundos."}
    except requests.exceptions.RequestException as e:
        err_msg = str(e)
        if hasattr(e, "response") and e.response is not None:
            try:
                err_body = e.response.json()
                err_msg = json.dumps(err_body) if isinstance(err_body, dict) else e.response.text or err_msg
            except Exception:
                err_msg = e.response.text or err_msg
        return {"success": False, "error": err_msg}
    except Exception as e:
        return {"success": False, "error": str(e)}
