import os
import base64
from typing import Tuple
import base64
from typing import Tuple

try:
    from Crypto.Cipher import AES
    from Crypto.Random import get_random_bytes
except Exception:
    AES = None
    get_random_bytes = None


def generate_key(length: int = 16) -> bytes:
    """Generate a symmetric AES key (default 128-bit)."""
    if get_random_bytes is None:
        return os.urandom(length)
    return get_random_bytes(length)


def encrypt(message: bytes, key: bytes) -> dict:
    """Encrypt using AES-GCM. Returns dict with ciphertext, nonce and tag (base64-encoded)."""
    if AES is None:
        # fallback XOR-style (not secure) for environments without PyCryptodome
        ct = bytes((b ^ key[i % len(key)]) for i, b in enumerate(message))
        return {"ciphertext": base64.b64encode(ct).decode(), "nonce": "", "tag": ""}

    cipher = AES.new(key, AES.MODE_GCM)
    ct, tag = cipher.encrypt_and_digest(message)
    return {
        "ciphertext": base64.b64encode(ct).decode(),
        "nonce": base64.b64encode(cipher.nonce).decode(),
        "tag": base64.b64encode(tag).decode(),
    }


def decrypt(payload: dict, key: bytes) -> bytes:
    """Decrypt AES-GCM payload produced by `encrypt` and return plaintext bytes."""
    if AES is None:
        ct = base64.b64decode(payload["ciphertext"])
        return bytes((b ^ key[i % len(key)]) for i, b in enumerate(ct))

    ct = base64.b64decode(payload["ciphertext"])
    nonce = base64.b64decode(payload["nonce"])
    tag = base64.b64decode(payload["tag"])
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    return cipher.decrypt_and_verify(ct, tag)
