import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core.logging import get_logger

logger = get_logger(__name__)


def _get_key(encryption_key: str) -> bytes:
    if len(encryption_key) < 32:
        encryption_key = encryption_key.ljust(32, "0")
    return encryption_key[:32].encode("utf-8")


def encrypt_password(plaintext: str, encryption_key: str) -> str:
    key = _get_key(encryption_key)
    nonce = os.urandom(12)
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
    return base64.b64encode(nonce + ciphertext).decode("utf-8")


def decrypt_password(encrypted: str, encryption_key: str) -> str:
    key = _get_key(encryption_key)
    raw = base64.b64decode(encrypted)
    nonce = raw[:12]
    ciphertext = raw[12:]
    aesgcm = AESGCM(key)
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext.decode("utf-8")
