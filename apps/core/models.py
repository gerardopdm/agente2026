"""
Modelos de configuración global (ej. system prompt del agente).
"""
from django.db import models


def get_global_system_prompt() -> str:
    """Devuelve el system prompt global configurado en admin. Vacío si no hay registro."""
    obj = GlobalAgentConfig.objects.first()
    return (obj.system_prompt or "").strip() if obj else ""


class GlobalAgentConfig(models.Model):
    """
    Configuración global del agente (singleton).
    Editable desde /admin; el system prompt se antepone a APIs y gráficas.
    """
    system_prompt = models.TextField(
        blank=True,
        default="",
        help_text="Instrucciones de sistema globales para el agente. Se anteponen a APIs y gráficas.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Configuración global del agente"
        verbose_name_plural = "Configuración global del agente"

    def __str__(self):
        return "System prompt global"
