from __future__ import annotations
import hashlib, os


def _mk_salt(n: int = 16) -> str:
    return os.urandom(n).hex()


def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    if salt is None:
        salt = _mk_salt()
    h = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return salt, h              


def verify_password(stored_salt: str, stored_hash: str, password: str) -> bool:
    _, h = hash_password(password, stored_salt)
    return h == stored_hash

