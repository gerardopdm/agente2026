from django.contrib import admin
from django import forms

from .models import LLMConnection


class LLMConnectionAdminForm(forms.ModelForm):
    """Form que permite editar la API key en claro (solo se guarda cifrada)."""
    api_key = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={"placeholder": "Dejar en blanco para no cambiar"}),
        label="API key",
        help_text="Solo rellenar si quieres cambiar la clave. No se muestra la guardada.",
    )

    class Meta:
        model = LLMConnection
        exclude = ("api_key_encrypted",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["api_key"].help_text = "Dejar en blanco para mantener la clave actual."

    def save(self, commit=True):
        obj = super().save(commit=False)
        raw = self.cleaned_data.get("api_key")
        if raw is not None and raw != "":
            obj.set_api_key(raw)
        if commit:
            obj.save()
        return obj


@admin.register(LLMConnection)
class LLMConnectionAdmin(admin.ModelAdmin):
    form = LLMConnectionAdminForm
    list_display = ("name", "provider", "default_model", "is_active", "is_default", "updated_at")
    list_filter = ("provider", "is_active", "is_default")
    search_fields = ("name", "default_model")
    ordering = ("-is_default", "name")
    fieldsets = (
        (None, {"fields": ("name", "provider", "base_url", "verify_ssl", "api_key", "default_model")}),
        ("Parámetros", {"fields": ("temperature", "max_tokens")}),
        ("Estado", {"fields": ("is_active", "is_default")}),
    )
