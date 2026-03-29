"""
Modelo de conexión a servidores LLM (Fase 2).
"""
from django.db import models

from .crypto_utils import decrypt_api_key, encrypt_api_key

PROVIDER_CHOICES = [
    ("openai", "OpenAI"),
    ("anthropic", "Anthropic"),
    ("google", "Google Gemini"),
    ("groq", "Groq"),
    ("ollama", "Ollama"),
]


class LLMConnection(models.Model):
    """Conexión a un proveedor de LLM (API key cifrada, parámetros)."""
    name = models.CharField(max_length=128)
    provider = models.CharField(max_length=32, choices=PROVIDER_CHOICES)
    base_url = models.URLField(max_length=512, blank=True, help_text="Opcional; por defecto la URL oficial del proveedor.")
    verify_ssl = models.BooleanField(default=True, help_text="Verificar certificado SSL (desactivar solo para servidores con certificado autofirmado o CA interna).")
    api_key_encrypted = models.TextField(blank=True, help_text="API key cifrada (Ollama puede dejarse vacío).")
    default_model = models.CharField(max_length=128, help_text="Ej: gpt-4o-mini, claude-3-5-sonnet, llama3.2, etc.")
    temperature = models.FloatField(default=0.7, blank=True)
    max_tokens = models.PositiveIntegerField(default=4096, blank=True)
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False, help_text="Solo una conexión activa puede ser por defecto.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "llms_connection"
        ordering = ["-is_default", "name"]
        verbose_name = "Conexión LLM"
        verbose_name_plural = "Conexiones LLM"

    def __str__(self):
        return f"{self.name} ({self.get_provider_display()})"

    def set_api_key(self, raw_key: str):
        """Guarda la API key cifrada."""
        self.api_key_encrypted = encrypt_api_key(raw_key or "")

    def get_api_key(self) -> str:
        """Devuelve la API key en claro (solo en memoria)."""
        return decrypt_api_key(self.api_key_encrypted or "")

    def save(self, *args, **kwargs):
        if self.is_default and self.is_active:
            LLMConnection.objects.filter(is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)
