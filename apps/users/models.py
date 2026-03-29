"""
Modelos de usuarios y roles (Fase 1; roles se usan en Fase 8).
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.Model):
    """Rol para control de acceso (Fase 8)."""
    name = models.CharField(max_length=64, unique=True)
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "users_role"
        ordering = ["name"]

    def __str__(self):
        return self.name


class User(AbstractUser):
    """Usuario con extensión para rol."""
    role = models.ForeignKey(
        Role,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
    )

    class Meta:
        db_table = "users_user"
        verbose_name = "user"
        verbose_name_plural = "users"

    def __str__(self):
        return self.username
