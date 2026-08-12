"""Validación del PIN de exportación (longitud mínima + aviso de fuerza).

No es un "PIN" numérico de 4-6 dígitos en el sentido tradicional: dado que
protege un archivo que puede contener semillas reales, se acepta cualquier
cadena de texto (más caracteres = más resistente a fuerza bruta offline,
incluso con Argon2id encareciendo cada intento)."""
from __future__ import annotations

MIN_LENGTH = 6
SHORT_NUMERIC_ONLY_THRESHOLD = 8


def validate_length(pin: str) -> None:
    if len(pin) < MIN_LENGTH:
        raise ValueError(f"El PIN debe tener al menos {MIN_LENGTH} caracteres")


def is_weak(pin: str) -> bool:
    """True si el PIN parece débil (corto y solo dígitos). No decide el
    mensaje mostrado al usuario — eso es responsabilidad de la capa de UI,
    para poder mostrarlo en el idioma activo (ver keygen.gui.i18n)."""
    return pin.isdigit() and len(pin) <= SHORT_NUMERIC_ONLY_THRESHOLD
