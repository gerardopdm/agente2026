"""
URL principal — Agente LLM 2026.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(url="/api/schema/swagger/", permanent=False)),
    path("admin/", admin.site.urls),
    path("health/", include("apps.core.urls")),
    path("auth/", include("apps.users.urls_auth")),
    path("api/schema/", include("config.urls_schema")),
    path("api/chat/", include("apps.llms.urls")),
    path("api/", include("apps.core.urls_api")),
    path("api/rag/", include("apps.rag.urls")),
    path("api/conversations/", include("apps.conversations.urls")),
    path("api/apis/", include("apps.apis.urls")),
]
if settings.DEBUG and settings.MEDIA_ROOT:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
