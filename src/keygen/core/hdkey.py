"""Wrapper delgado sobre embit.bip32 para derivación HD (BIP32).

Toda la aritmética de curva elíptica y serialización base58check vive en
embit; este módulo solo expone una API mínima y explícita para el resto de
`core/` (evita que el resto del código dependa directamente de detalles
internos de embit)."""
from __future__ import annotations

from embit import bip32 as _bip32
from embit import networks as _networks

MAINNET = _networks.NETWORKS["main"]
TESTNET = _networks.NETWORKS["test"]


def root_from_seed(seed: bytes) -> _bip32.HDKey:
    """Deriva la clave HD raíz (m) a partir de una semilla BIP39 de 64 bytes."""
    return _bip32.HDKey.from_seed(seed)


def derive(root: _bip32.HDKey, path: str) -> _bip32.HDKey:
    """Deriva una clave hija a partir de `root` siguiendo `path`
    (ej. "m/48h/0h/0h/2h"). Acepta tanto "h"/"H" como "'" para índices
    endurecidos (hardened), según lo que acepte embit."""
    return root.derive(path)


def fingerprint_hex(key: _bip32.HDKey) -> str:
    """Fingerprint de 4 bytes de la clave, en hexadecimal (para descriptors)."""
    return key.my_fingerprint.hex()


def to_xprv(key: _bip32.HDKey, network=MAINNET) -> str:
    """Serializa una clave privada extendida en base58check (xprv/tprv...)."""
    return key.to_base58(network["xprv"])


def to_xpub(key: _bip32.HDKey, network=MAINNET) -> str:
    """Serializa la clave pública extendida correspondiente en base58check."""
    return key.to_public().to_base58(network["xpub"])


def parse_path(path: str) -> list[int]:
    """Convierte una ruta de derivación en texto (ej. "m/48h/0h/0h/2h") a la
    lista de índices de 32 bits que representa (con el bit hardened aplicado)."""
    return _bip32.parse_path(path)
