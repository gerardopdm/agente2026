from django.contrib import admin
from .models import GlobalAgentConfig


@admin.register(GlobalAgentConfig)
class GlobalAgentConfigAdmin(admin.ModelAdmin):
    list_display = ("__str__", "updated_at")
    fields = ("system_prompt", "updated_at")
    readonly_fields = ("updated_at",)

    def has_add_permission(self, request):
        # Solo permitir añadir si no existe ningún registro (singleton)
        return not GlobalAgentConfig.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
