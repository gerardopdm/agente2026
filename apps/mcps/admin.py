from django.contrib import admin
from django import forms
from django.utils.html import format_html

from .models import MCPConnection


class MCPConnectionAdminForm(forms.ModelForm):
    """Form que permite editar credenciales en claro (solo se guardan cifradas)."""
    credentials = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={"placeholder": "Dejar en blanco para no cambiar"}),
        label="Credenciales",
        help_text="Secretos para el MCP (API key, token). No se muestra el valor guardado.",
    )

    class Meta:
        model = MCPConnection
        exclude = ("credentials_encrypted", "last_healthcheck_at", "last_healthcheck_status")

    def save(self, commit=True):
        obj = super().save(commit=False)
        raw = self.cleaned_data.get("credentials")
        if raw is not None and raw != "":
            obj.set_credentials(raw)
        if commit:
            obj.save()
        return obj


@admin.register(MCPConnection)
class MCPConnectionAdmin(admin.ModelAdmin):
    form = MCPConnectionAdminForm
    list_display = (
        "name",
        "slug",
        "transport_type",
        "is_active",
        "health_status",
        "timeout_seconds",
        "updated_at",
    )
    list_filter = ("transport_type", "is_active")
    search_fields = ("name", "slug", "description")
    ordering = ("-priority", "name")
    readonly_fields = ("last_healthcheck_at", "last_healthcheck_status")
    fieldsets = (
        (None, {"fields": ("name", "slug", "description", "credentials")}),
        ("Conexión", {"fields": ("transport_type", "connection_config", "timeout_seconds")}),
        ("Agente", {"fields": ("tool_name_prefix", "priority")}),
        ("Estado", {"fields": ("is_active", "last_healthcheck_at", "last_healthcheck_status")}),
    )

    def health_status(self, obj):
        if not obj.last_healthcheck_at:
            return "—"
        status = obj.last_healthcheck_status or "unknown"
        color = "green" if status == "ok" else "red" if status == "error" else "gray"
        return format_html(
            '<span style="color: {};">{}</span>',
            color,
            status,
        )

    health_status.short_description = "Estado"
