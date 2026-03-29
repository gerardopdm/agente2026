"""
Cifrado de API keys en reposo (RNF-04).
Usa Fernet (AES) con clave derivada de SECRET_KEY.
"""
import base64
import hashlib
from django.conf import settings


def _get_fernet_key():
    """Deriva una clave Fernet de 32 bytes desde SECRET_KEY."""
    key = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    return base64.urlsafe_b64encode(key)


def encrypt_api_key(plain: str) -> str:
    """Cifra una API key para guardar en BD."""
    if not plain:
        return ""
    from cryptography.fernet import Fernet
    f = Fernet(_get_fernet_key())
    return f.encrypt(plain.encode()).decode()


def decrypt_api_key(encrypted: str) -> str:
    """Descifra una API key leída de BD."""
    if not encrypted:
        return ""
    from cryptography.fernet import Fernet
    f = Fernet(_get_fernet_key())
    try:
        return f.decrypt(encrypted.encode()).decode()
    except Exception:
        return ""
