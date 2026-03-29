from django.urls import path
from . import views

urlpatterns = [
    path("query/", views.rag_query),
    path("upload/", views.rag_upload),
    path("documents/", views.rag_document_list),
    path("documents/<int:pk>/", views.rag_document_delete),
    path("documents/<int:pk>/chunks/", views.rag_document_chunks),
    path("documents/<int:pk>/reindex/", views.rag_reindex),
]
