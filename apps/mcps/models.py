"""
Modelo de conexión a servidores MCP (Fase 6).
Cada registro define un servidor MCP (stdio o SSE) parametrizable desde BD.
"""
from django.db import models

from apps.llms.crypto_utils import decrypt_api_key, encrypt_api_key

TRANSPORT_STDIO = "stdio"
TRANSPORT_SSE = "sse"

TRANSPORT_CHOICES = [
    (TRANSPORT_STDIO, "Stdio (proceso local)"),
    (TRANSPORT_SSE, "SSE (HTTP remoto)"),
]


class MCPConnection(models.Model):
    """
    Conexión a un servidor MCP.
    Define transporte (stdio/SSE), parámetros de conexión y credenciales cifradas.
    """
    name = models.CharField(max_length=128, help_text="Nombre identificativo del servidor MCP")
    slug = models.SlugField(
        max_length=64,
        unique=True,
        help_text="Identificador técnico estable (ej: ventas-demo, filesystem-corp)",
    )
    description = models.TextField(blank=True, help_text="Descripción funcional del MCP")
    is_active = models.BooleanField(default=True)

    transport_type = models.CharField(
        max_length=24,
        choices=TRANSPORT_CHOICES,
        default=TRANSPORT_STDIO,
    )
    connection_config = models.JSONField(
        default=dict,
        help_text=(
            "Configuración según transporte: "
            "stdio: command, args, cwd, env; "
            "sse: url, headers"
        ),
    )
    credentials_encrypted = models.TextField(
        blank=True,
        help_text="Credenciales o secretos cifrados (API key, token, etc.) si el MCP lo requiere.",
    )

    tool_name_prefix = models.CharField(
        max_length=32,
        blank=True,
        help_text="Prefijo para las tools (ej: ventas) para evitar colisiones. Si vacío se usa slug.",
    )
    timeout_seconds = models.PositiveIntegerField(default=30, blank=True)
    priority = models.IntegerField(default=0, help_text="Orden de carga/visualización (mayor = primero)")

    last_healthcheck_at = models.DateTimeField(null=True, blank=True)
    last_healthcheck_status = models.CharField(max_length=32, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "mcps_connection"
        ordering = ["-priority", "name"]
        verbose_name = "Conexión MCP"
        verbose_name_plural = "Conexiones MCP"

    def __str__(self):
        return f"{self.name} ({self.slug})"

    def set_credentials(self, raw: str):
        """Guarda las credenciales cifradas."""
        self.credentials_encrypted = encrypt_api_key(raw or "")

    def get_credentials(self) -> str:
        """Devuelve las credenciales en claro (solo en memoria)."""
        return decrypt_api_key(self.credentials_encrypted or "")

    def get_tool_prefix(self) -> str:
        """Prefijo para nombres de tools (slug si no hay tool_name_prefix)."""
        return (self.tool_name_prefix or self.slug).strip() or self.slug
