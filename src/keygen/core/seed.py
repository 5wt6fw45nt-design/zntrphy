"""Deriva la semilla BIP39 (con passphrase opcional, la "palabra 25") y la
clave HD raíz (BIP32) correspondiente, a partir de un mnemonic ya validado."""
from __future__ import annotations

from embit.bip32 import HDKey

from . import hdkey as _hdkey
from . import mnemonic as _mnemonic


def seed_from_mnemonic(mnemonic: str, passphrase: str = "") -> bytes:
    """Semilla de 64 bytes. Lanza ValueError si el mnemonic no es válido."""
    if not _mnemonic.validate_mnemonic(mnemonic):
        raise ValueError("Mnemonic inválido: palabra desconocida o checksum incorrecto")
    return _mnemonic.mnemonic_to_seed(mnemonic, passphrase=passphrase)


def root_key_from_mnemonic(mnemonic: str, passphrase: str = "") -> HDKey:
    """Clave HD raíz (m) lista para derivar rutas BIP32/44/48/84 etc."""
    seed = seed_from_mnemonic(mnemonic, passphrase=passphrase)
    return _hdkey.root_from_seed(seed)
