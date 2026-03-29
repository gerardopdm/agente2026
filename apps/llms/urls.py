from django.urls import path
from . import views

urlpatterns = [
    path("test-llm/", views.test_llm, name="test_llm"),
]
