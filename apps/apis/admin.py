from django.contrib import admin
from django import forms

from .models import APIConnection


class APIConnectionAdminForm(forms.ModelForm):
    """Form que permite editar credenciales en claro (solo se guardan cifradas)."""
    credentials = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={"placeholder": "Dejar en blanco para no cambiar"}),
        label="Credenciales",
        help_text="Token Bearer, 'usuario:contraseña' para Basic, o API key para cabecera. No se muestra la guardada.",
    )

    class Meta:
        model = APIConnection
        exclude = ("credentials_encrypted",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["credentials"].help_text = "Dejar en blanco para mantener las credenciales actuales."

    def save(self, commit=True):
        obj = super().save(commit=False)
        raw = self.cleaned_data.get("credentials")
        if raw is not None and raw != "":
            obj.set_credentials(raw)
        if commit:
            obj.save()
        return obj


@admin.register(APIConnection)
class APIConnectionAdmin(admin.ModelAdmin):
    form = APIConnectionAdminForm
    list_display = ("name", "base_url", "auth_method", "is_active", "timeout_seconds", "updated_at")
    list_filter = ("auth_method", "is_active")
    search_fields = ("name", "base_url")
    ordering = ("name",)
    fieldsets = (
        (None, {"fields": ("name", "base_url", "credentials", "auth_method", "auth_header_name")}),
        ("Parámetros", {"fields": ("default_params", "timeout_seconds")}),
        ("Estado", {"fields": ("is_active",)}),
    )
