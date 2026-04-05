from __future__ import annotations
import hashlib
import hmac
import os

def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def hmac_sha256_hex(key: bytes, data: bytes) -> str:
    return hmac.new(key, data, hashlib.sha256).hexdigest()

def rand_priv() -> bytes:
    return os.urandom(32)

def pub_from_priv(priv: bytes) -> str:
    return sha256_hex(priv)