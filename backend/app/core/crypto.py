from __future__ import annotations

import base64
import os
from typing import Tuple

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes

from app.core.config import settings


def _derive_key(secret: str) -> bytes:
    """Derive a 32-byte key from the app SECRET_KEY using SHA-256.

    Note: For MVP we use a simple hash-based derivation. In production, prefer HKDF with salt.
    """
    digest = hashes.Hash(hashes.SHA256())
    digest.update(secret.encode("utf-8"))
    return digest.finalize()  # 32 bytes


def encrypt_json(plaintext_json: str) -> Tuple[str, str]:
    """Encrypt a JSON string using AES-GCM.

    Returns (ciphertext_b64, nonce_b64)
    """
    key = _derive_key(settings.SECRET_KEY)
    aesgcm = AESGCM(key)
    # 96-bit nonce for AES-GCM
    nonce = os.urandom(12)
    ct = aesgcm.encrypt(nonce, plaintext_json.encode("utf-8"), associated_data=None)
    return base64.b64encode(ct).decode("ascii"), base64.b64encode(nonce).decode("ascii")


def decrypt_json(ciphertext_b64: str, nonce_b64: str) -> str:
    """Decrypt a JSON string using AES-GCM.

    Returns plaintext string. Raises on failure.
    """
    key = _derive_key(settings.SECRET_KEY)
    aesgcm = AESGCM(key)
    ct = base64.b64decode(ciphertext_b64)
    nonce = base64.b64decode(nonce_b64)
    pt = aesgcm.decrypt(nonce, ct, associated_data=None)
    return pt.decode("utf-8")
