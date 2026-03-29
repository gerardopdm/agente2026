from django.contrib import admin, messages
from django.utils.translation import gettext_lazy as _

from .models import IndexedDocument
from .ingest import index_document, reindex_document


@admin.register(IndexedDocument)
class IndexedDocumentAdmin(admin.ModelAdmin):
    list_display = ("name", "doc_type", "status", "chunk_count", "chunk_strategy", "uploaded_at", "indexed_at")
    list_filter = ("doc_type", "status", "chunk_strategy")
    search_fields = ("name", "error_message")
    readonly_fields = ("chunk_count", "uploaded_at", "indexed_at", "created_at", "updated_at", "error_message")
    ordering = ("-uploaded_at",)
    actions = ["accion_indexar"]

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # Si tiene archivo y está pendiente (o recién creado), indexar al guardar desde el admin
        if obj.file and obj.status in (IndexedDocument.STATUS_PENDING, IndexedDocument.STATUS_ERROR):
            try:
                index_document(obj)
                self.message_user(request, _("Documento indexado correctamente."), messages.SUCCESS)
            except Exception as e:
                self.message_user(request, _("Error al indexar: %(error)s") % {"error": str(e)}, messages.ERROR)

    @admin.action(description=_("Indexar documentos seleccionados"))
    def accion_indexar(self, request, queryset):
        ok, err = 0, 0
        for doc in queryset:
            if not doc.file:
                err += 1
                continue
            try:
                reindex_document(doc)
                ok += 1
            except Exception:
                err += 1
        if ok:
            self.message_user(request, _("%(n)s documento(s) indexados.") % {"n": ok}, messages.SUCCESS)
        if err:
            self.message_user(request, _("%(n)s documento(s) con error (sin archivo o fallo al indexar).") % {"n": err}, messages.WARNING)
