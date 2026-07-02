import os
import base64


def generate_keypair():
    """Simulate Kyber keypair generation. Returns (public, private) as bytes placeholders."""
    pub = base64.b64encode(os.urandom(32)).decode()
    priv = base64.b64encode(os.urandom(32)).decode()
    return pub, priv


def encapsulate(public_key) -> dict:
    """Simulate encapsulation: return ciphertext and shared secret (bytes)."""
    # In real Kyber, shared_secret is derived; here we simulate with random bytes
    shared = os.urandom(32)
    # embed the shared secret in the ciphertext payload so decapsulation can recover it
    payload = shared + os.urandom(32)
    ct = base64.b64encode(payload).decode()
    return {"ciphertext": ct, "shared_secret": base64.b64encode(shared).decode()}


def decapsulate(ciphertext: str, private_key: str) -> bytes:
    """Simulate decapsulation and return the shared secret bytes."""
    # recover the shared secret from the ciphertext payload (as we embedded it in encapsulate)
    try:
        payload = base64.b64decode(ciphertext)
        return payload[:32]
    except Exception:
        return b"" 
