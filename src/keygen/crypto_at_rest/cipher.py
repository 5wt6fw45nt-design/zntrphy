"""Envelope de cifrado en reposo para el archivo de exportación: AES-256-GCM
con clave derivada del PIN vía Argon2id (ver `kdf.py`).

El envelope es un dict JSON-serializable con TODOS los parámetros no
secretos necesarios para reproducir el descifrado (salt, parámetros de
Argon2id, nonce). Los datos de estos campos (todo salvo `ciphertext`) se
incluyen como AAD (associated data) de GCM — así, si alguien manipula el
salt, los parámetros de Argon2id, el nonce, o intenta hacer downgrade del
formato, el tag de autenticación de GCM lo detecta y `decrypt()` falla en
vez de derivar silenciosamente una clave distinta o aceptar un formato
alterado."""
from __future__ import annotations

import base64
import json
import secrets

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import kdf as _kdf
from ..util.memory_hygiene import wipe as _wipe

FORMAT_TAG = "zntrphy-export-v1"
NONCE_LENGTH = 12  # bytes, estándar para AES-GCM


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _unb64(data: str) -> bytes:
    return base64.b64decode(data.encode("ascii"))


def _build_aad(header: dict) -> bytes:
    return json.dumps(header, sort_keys=True, separators=(",", ":")).encode("utf-8")


def encrypt(plaintext: bytes, pin: str) -> dict:
    """Cifra `plaintext` con una clave derivada de `pin`. Devuelve un dict
    listo para serializar a JSON y escribir a disco."""
    salt = _kdf.generate_salt()
    nonce = secrets.token_bytes(NONCE_LENGTH)

    header = {
        "format": FORMAT_TAG,
        "kdf": {
            "name": "argon2id",
            "salt": _b64(salt),
            "iterations": _kdf.DEFAULT_ITERATIONS,
            "lanes": _kdf.DEFAULT_LANES,
            "memory_cost_kib": _kdf.DEFAULT_MEMORY_COST_KIB,
            "length": _kdf.KEY_LENGTH,
        },
        "cipher": {"name": "aes-256-gcm", "nonce": _b64(nonce)},
    }
    aad = _build_aad(header)

    key_buf = bytearray(_kdf.KEY_LENGTH)
    _kdf.derive_key_into(pin, salt, key_buf)
    try:
        ciphertext = AESGCM(bytes(key_buf)).encrypt(nonce, plaintext, aad)
    finally:
        _wipe(key_buf)  # best-effort — ver util.memory_hygiene

    envelope = dict(header)
    envelope["ciphertext"] = _b64(ciphertext)
    return envelope


def decrypt(envelope: dict, pin: str) -> bytes:
    """Descifra un envelope producido por `encrypt()`. Lanza ValueError si
    el PIN es incorrecto, o si el archivo fue manipulado/corrompido."""
    if envelope.get("format") != FORMAT_TAG:
        raise ValueError("Formato de archivo desconocido o no soportado")
    try:
        kdf_params = envelope["kdf"]
        salt = _unb64(kdf_params["salt"])
        nonce = _unb64(envelope["cipher"]["nonce"])
        ciphertext = _unb64(envelope["ciphertext"])
    except (KeyError, ValueError) as e:
        raise ValueError(f"Archivo corrupto o con formato inválido: {e}") from e

    header = {k: v for k, v in envelope.items() if k != "ciphertext"}
    aad = _build_aad(header)

    key_buf = bytearray(kdf_params["length"])
    _kdf.derive_key_into(
        pin,
        salt,
        key_buf,
        iterations=kdf_params["iterations"],
        lanes=kdf_params["lanes"],
        memory_cost_kib=kdf_params["memory_cost_kib"],
    )
    try:
        return AESGCM(bytes(key_buf)).decrypt(nonce, ciphertext, aad)
    except InvalidTag as e:
        raise ValueError("PIN incorrecto, o el archivo fue corrompido/manipulado") from e
    finally:
        _wipe(key_buf)  # best-effort — ver util.memory_hygiene
