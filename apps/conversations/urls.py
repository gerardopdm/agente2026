# URLs de conversaciones (Fase 4).
from django.urls import path
from . import views

urlpatterns = [
    path("", views.conversation_list_or_create),
    path("system-prompt/", views.conversation_system_prompt),
    path("<int:pk>/", views.conversation_detail),
    path("<int:pk>/status/", views.conversation_status),
    path("<int:pk>/messages/", views.conversation_send_message),
]
