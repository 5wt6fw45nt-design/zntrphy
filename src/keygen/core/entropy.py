"""Fuente de entropía criptográficamente segura, con mezcla opcional de
entropía suplementaria (dados, movimiento del mouse) proporcionada por el usuario.

La entropía suplementaria nunca reemplaza al CSPRNG del sistema operativo:
se combina mediante XOR contra una expansión SHA-256 en modo contador. Esta
combinación es segura en el sentido "one-time-pad": si csprng_entropy es
uniformemente aleatoria, el resultado no puede ser MENOS aleatorio que
csprng_entropy sola, sin importar qué tan débil (o incluso adversarial) sea
el suplemento. El suplemento solo puede sumar seguridad, nunca restarla.
"""
from __future__ import annotations

import hashlib
import math
import secrets

DICE_FACES = 6
DICE_BITS_PER_ROLL = math.log2(DICE_FACES)


def generate_csprng_entropy(n_bytes: int) -> bytes:
    """Bytes aleatorios criptográficamente seguros, provenientes del CSPRNG del SO."""
    if n_bytes <= 0:
        raise ValueError("n_bytes debe ser positivo")
    return secrets.token_bytes(n_bytes)


def _stretch(supplement: bytes, n_bytes: int) -> bytes:
    """Expande entropía suplementaria de longitud arbitraria a exactamente
    n_bytes, usando SHA-256 en modo contador: SHA256(supplement || contador)."""
    out = bytearray()
    counter = 0
    while len(out) < n_bytes:
        out += hashlib.sha256(supplement + counter.to_bytes(4, "big")).digest()
        counter += 1
    return bytes(out[:n_bytes])


def mix_entropy(csprng_entropy: bytes, supplement: bytes | None) -> bytes:
    """Combina la entropía del CSPRNG con entropía suplementaria opcional
    mediante XOR. Si no hay suplemento, devuelve csprng_entropy sin cambios."""
    if not supplement:
        return csprng_entropy
    stretched = _stretch(supplement, len(csprng_entropy))
    return bytes(a ^ b for a, b in zip(csprng_entropy, stretched))


def dice_entropy_bits(rolls: str) -> float:
    """Estima los bits de entropía aportados por una cadena de tiradas de
    dado de 6 caras (ignora cualquier carácter que no sea un dígito 1-6)."""
    digits = [c for c in rolls if c in "123456"]
    return len(digits) * DICE_BITS_PER_ROLL


def dice_rolls_to_bytes(rolls: str) -> bytes:
    """Codifica una cadena de tiradas de dado (dígitos 1-6) como bytes crudos,
    listos para pasar por _stretch()/mix_entropy()."""
    digits = [c for c in rolls if c in "123456"]
    if not digits:
        return b""
    return bytes(int(d) for d in digits)


def mouse_events_to_bytes(events: list[tuple[float, float, float]]) -> bytes:
    """Codifica muestras de movimiento del mouse (x, y, timestamp) como bytes
    crudos, listos para pasar por _stretch()/mix_entropy()."""
    buf = bytearray()
    for x, y, t in events:
        buf += int(x).to_bytes(4, "big", signed=True)
        buf += int(y).to_bytes(4, "big", signed=True)
        buf += int(t * 1_000_000).to_bytes(8, "big", signed=True)
    return bytes(buf)
