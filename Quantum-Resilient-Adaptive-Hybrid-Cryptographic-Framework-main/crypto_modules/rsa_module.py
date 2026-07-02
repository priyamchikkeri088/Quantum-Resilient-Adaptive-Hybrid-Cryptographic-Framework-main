import base64
from typing import Tuple

try:
    from cryptography.hazmat.primitives.asymmetric import rsa, padding
    from cryptography.hazmat.primitives import serialization, hashes
    from cryptography.hazmat.backends import default_backend
except Exception:
    rsa = None


def generate_keypair(key_size: int = 2048):
    """Generate RSA private/public key pair. Returns (private_key_obj, public_key_obj)."""
    if rsa is None:
        return None, None

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=key_size, backend=default_backend())
    public_key = private_key.public_key()
    return private_key, public_key


def encrypt_key(sym_key: bytes, public_key) -> bytes:
    """Encrypt a symmetric key using RSA OAEP and return base64 ciphertext."""
    if public_key is None:
        return base64.b64encode(sym_key)

    ct = public_key.encrypt(
        sym_key,
        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
    )
    return base64.b64encode(ct)


def decrypt_key(enc_key_b64: bytes, private_key) -> bytes:
    """Decrypt base64-encoded RSA-encrypted symmetric key."""
    data = base64.b64decode(enc_key_b64)
    if private_key is None:
        return data

    pt = private_key.decrypt(
        data,
        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
    )
    return pt


def serialize_public_key(public_key) -> bytes:
    if public_key is None:
        return b""
    return public_key.public_bytes(encoding=serialization.Encoding.PEM, format=serialization.PublicFormat.SubjectPublicKeyInfo)


def serialize_private_key(private_key) -> bytes:
    if private_key is None:
        return b""
    return private_key.private_bytes(encoding=serialization.Encoding.PEM, format=serialization.PrivateFormat.TraditionalOpenSSL, encryption_algorithm=serialization.NoEncryption())
