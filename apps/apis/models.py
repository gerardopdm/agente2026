"""
Modelo de conexión a APIs REST (Fase 5).
"""
from django.db import models

from apps.llms.crypto_utils import decrypt_api_key, encrypt_api_key

AUTH_NONE = "none"
AUTH_BEARER = "bearer"
AUTH_BASIC = "basic"
AUTH_API_KEY_HEADER = "api_key_header"

AUTH_CHOICES = [
    (AUTH_NONE, "Sin autenticación"),
    (AUTH_BEARER, "Bearer token"),
    (AUTH_BASIC, "HTTP Basic (usuario:contraseña)"),
    (AUTH_API_KEY_HEADER, "API Key en cabecera"),
]


class APIConnection(models.Model):
    """
    Conexión a una API REST externa.
    URL base, método de autenticación, credenciales cifradas y parámetros por defecto.
    """
    name = models.CharField(max_length=128, help_text="Nombre identificativo de la API (ej: Ventas, CRM)")
    base_url = models.URLField(
        max_length=512,
        help_text="URL base sin barra final (ej: https://api.ejemplo.com/v1)",
    )
    auth_method = models.CharField(
        max_length=24,
        choices=AUTH_CHOICES,
        default=AUTH_NONE,
    )
    credentials_encrypted = models.TextField(
        blank=True,
        help_text="Credenciales cifradas: token Bearer, 'usuario:contraseña' para Basic, o API key para cabecera.",
    )
    auth_header_name = models.CharField(
        max_length=64,
        blank=True,
        help_text="Nombre de la cabecera para API Key (ej: X-API-Key). Solo si auth_method=api_key_header.",
    )
    default_params = models.JSONField(
        default=dict,
        blank=True,
        help_text="Parámetros por defecto (query o body) en formato JSON.",
    )
    timeout_seconds = models.PositiveIntegerField(
        default=30,
        blank=True,
        help_text="Timeout en segundos para las peticiones.",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "apis_connection"
        ordering = ["name"]
        verbose_name = "Conexión API"
        verbose_name_plural = "Conexiones API"

    def __str__(self):
        return f"{self.name} ({self.base_url})"

    def set_credentials(self, raw: str):
        """Guarda las credenciales cifradas."""
        self.credentials_encrypted = encrypt_api_key(raw or "")

    def get_credentials(self) -> str:
        """Devuelve las credenciales en claro (solo en memoria)."""
        return decrypt_api_key(self.credentials_encrypted or "")
