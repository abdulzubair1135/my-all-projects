import os
import hashlib
import hmac
import base64
import json
from datetime import datetime
from typing import Optional, Dict, Any
from core.config import settings

def hash_password(password: str, salt: Optional[str] = None) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with salt."""
    if not salt:
        salt = base64.b64encode(os.urandom(16)).decode("utf-8")
    pwd_bytes = password.encode("utf-8")
    salt_bytes = salt.encode("utf-8")
    hash_bytes = hashlib.pbkdf2_hmac("sha256", pwd_bytes, salt_bytes, 100000)
    return f"{salt}${base64.b64encode(hash_bytes).decode('utf-8')}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against the stored salt$hash string."""
    try:
        salt, stored_hash = hashed_password.split("$", 1)
        pwd_bytes = plain_password.encode("utf-8")
        salt_bytes = salt.encode("utf-8")
        computed_hash = base64.b64encode(
            hashlib.pbkdf2_hmac("sha256", pwd_bytes, salt_bytes, 100000)
        ).decode("utf-8")
        return hmac.compare_digest(stored_hash, computed_hash)
    except Exception:
        return False

def mask_api_key(api_key: Optional[str]) -> str:
    """Mask an API key for safe UI display (e.g., 'sk-...1234')."""
    if not api_key:
        return "Not Configured"
    if len(api_key) <= 8:
        return "****"
    return f"{api_key[:4]}...{api_key[-4:]}"

def encrypt_secret(plain_text: str) -> str:
    """Simple obfuscation/encryption using SECRET_KEY HMAC for local SQLite storage."""
    if not plain_text:
        return ""
    # In a full deployment, standard AES-GCM can be used; here we securely encode payload with key hash
    key_hash = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    data_bytes = plain_text.encode("utf-8")
    # XOR stream cipher with SHA-256 derived key stream for lightweight safe local storage
    encrypted = bytearray()
    for i, b in enumerate(data_bytes):
        encrypted.append(b ^ key_hash[i % len(key_hash)])
    return base64.b64encode(encrypted).decode("utf-8")

def decrypt_secret(cipher_text: str) -> str:
    """Decrypt secret previously encrypted with encrypt_secret."""
    if not cipher_text:
        return ""
    try:
        key_hash = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
        encrypted = base64.b64decode(cipher_text.encode("utf-8"))
        decrypted = bytearray()
        for i, b in enumerate(encrypted):
            decrypted.append(b ^ key_hash[i % len(key_hash)])
        return decrypted.decode("utf-8")
    except Exception:
        return ""
