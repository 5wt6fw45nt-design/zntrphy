"""Derivación de clave desde el PIN del usuario, vía Argon2id.

Parámetros por default: memory_cost=64 MiB, iterations=3, lanes=4 — el
perfil "segundo recomendado" de RFC 9106 para Argon2id (~1s en hardware
modesto), y el default actual sugerido por OWASP para uso general. Se usa
`cryptography.hazmat.primitives.kdf.argon2.Argon2id` (requiere
`cryptography>=44.0.0`, ya nativo en el paquete — no agrega una segunda
dependencia compilada como sí lo haría `argon2-cffi`)."""
from __future__ import annotations

import secrets

from cryptography.hazmat.primitives.kdf.argon2 import Argon2id

KEY_LENGTH = 32  # bytes -> AES-256
SALT_LENGTH = 16  # bytes

DEFAULT_ITERATIONS = 3
DEFAULT_LANES = 4
DEFAULT_MEMORY_COST_KIB = 65536  # 64 MiB


def generate_salt() -> bytes:
    return secrets.token_bytes(SALT_LENGTH)


def derive_key(
    pin: str,
    salt: bytes,
    *,
    iterations: int = DEFAULT_ITERATIONS,
    lanes: int = DEFAULT_LANES,
    memory_cost_kib: int = DEFAULT_MEMORY_COST_KIB,
    length: int = KEY_LENGTH,
) -> bytes:
    """Deriva una clave de `length` bytes a partir del PIN, con Argon2id.

    Los parámetros (salt, iterations, lanes, memory_cost_kib) se guardan
    junto al archivo cifrado (no son secretos) para poder reproducir
    exactamente la misma derivación al descifrar, incluso si los defaults
    de una versión futura de la app cambiaran."""
    kdf = Argon2id(
        salt=salt,
        length=length,
        iterations=iterations,
        lanes=lanes,
        memory_cost=memory_cost_kib,
        ad=None,
        secret=None,
    )
    return kdf.derive(pin.encode("utf-8"))


def derive_key_into(
    pin: str,
    salt: bytes,
    buf: bytearray,
    *,
    iterations: int = DEFAULT_ITERATIONS,
    lanes: int = DEFAULT_LANES,
    memory_cost_kib: int = DEFAULT_MEMORY_COST_KIB,
) -> None:
    """Igual que `derive_key`, pero escribe la clave en `buf` (bytearray
    provisto por el caller) en vez de devolver un `bytes` inmutable. Permite
    que el caller borre la clave de memoria (`util.memory_hygiene.wipe`) en
    cuanto termina de usarla — ver la limitación honesta documentada ahí."""
    kdf = Argon2id(
        salt=salt,
        length=len(buf),
        iterations=iterations,
        lanes=lanes,
        memory_cost=memory_cost_kib,
        ad=None,
        secret=None,
    )
    kdf.derive_into(pin.encode("utf-8"), buf)
