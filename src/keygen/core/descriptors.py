"""Construcción y verificación de output descriptors (BIP-380).

Los descriptors se arman como texto (con la info de origen de clave
`[fingerprint/ruta]xpub.../0/*`) y luego se validan haciéndolos pasar por
`embit.descriptor.descriptor.Descriptor.from_string()` — si embit no puede
parsear lo que construimos, es una señal de que el descriptor está mal
formado. El checksum BIP-380 se calcula con `embit.descriptor.checksum`,
que fue verificado contra el vector oficial de ejemplo de BIP-380
(`raw(deadbeef)` -> `89f8spxm`) y contra el test suite de Bitcoin Core
para `sortedmulti`/`wsh` (ver tests/test_vectors_bip48_descriptors.py).

Se usa siempre el prefijo `xpub`/`xprv` (no `zpub`/`ypub`/slip-132) dentro de
los descriptors, siguiendo la convención estándar de wallets basadas en
descriptors (Bitcoin Core, Sparrow, Electrum): el tipo de script ya lo indica
el envoltorio del descriptor (`wpkh(...)`, `wsh(...)`, etc.), no el prefijo
de la clave.
"""
from __future__ import annotations

from dataclasses import dataclass

from embit.bip32 import HDKey
from embit.descriptor import checksum as _checksum
from embit.descriptor.descriptor import Descriptor

from . import hdkey as _hdkey
from .hdkey import MAINNET

# Rutas de cuenta BIP44/49/84 estándar para single-sig, cuenta 0, mainnet.
BIP84_NATIVE_SEGWIT_PATH = "m/84h/0h/0h"  # wpkh — recomendado por defecto
BIP49_NESTED_SEGWIT_PATH = "m/49h/0h/0h"  # sh(wpkh(...))
BIP44_LEGACY_PATH = "m/44h/0h/0h"  # pkh


@dataclass(frozen=True)
class SinglesigDescriptors:
    script_type: str
    account_path: str
    fingerprint: str
    account_xpub: str
    receive: str  # descriptor externo (recepción), con checksum
    change: str  # descriptor interno (cambio), con checksum


def _wrap(script_type: str, inner: str) -> str:
    if script_type == "wpkh":
        return f"wpkh({inner})"
    if script_type == "sh_wpkh":
        return f"sh(wpkh({inner}))"
    if script_type == "pkh":
        return f"pkh({inner})"
    raise ValueError(f"script_type desconocido: {script_type}")


def build_singlesig_descriptors(
    root: HDKey,
    account_path: str = BIP84_NATIVE_SEGWIT_PATH,
    script_type: str = "wpkh",
    network=MAINNET,
) -> SinglesigDescriptors:
    """Construye los descriptors de recepción y cambio para una cuenta
    single-sig derivada de `root` en `account_path`.

    `script_type`: "wpkh" (nativo segwit, recomendado), "sh_wpkh" (segwit
    anidado) o "pkh" (legacy). `network`: MAINNET (default) o TESTNET de
    `keygen.core.hdkey` — determina el prefijo xpub/tpub serializado en el
    descriptor. El producto en sí solo expone mainnet; el parámetro existe
    para poder verificar el pipeline completo contra Sparrow/Electrum en
    modo testnet sin tocar claves reales."""
    fingerprint = _hdkey.fingerprint_hex(root)
    account = _hdkey.derive(root, account_path)
    xpub = _hdkey.to_xpub(account, network=network)
    origin = f"[{fingerprint}/{account_path[2:]}]"  # quitar el "m" inicial

    receive_raw = _wrap(script_type, f"{origin}{xpub}/0/*")
    change_raw = _wrap(script_type, f"{origin}{xpub}/1/*")

    receive = _checksum.add_checksum(receive_raw)
    change = _checksum.add_checksum(change_raw)

    # Verificación: si embit no puede parsear lo que acabamos de construir,
    # es una señal de un descriptor mal formado — fallar ruidosamente aquí
    # en vez de entregar un descriptor potencialmente inválido al usuario.
    Descriptor.from_string(receive)
    Descriptor.from_string(change)

    return SinglesigDescriptors(
        script_type=script_type,
        account_path=account_path,
        fingerprint=fingerprint,
        account_xpub=xpub,
        receive=receive,
        change=change,
    )


def derive_address(descriptor_str: str, index: int, network=MAINNET) -> str:
    """Dirección para el índice dado de un descriptor con wildcard (.../*).

    IMPORTANTE: embit no infiere la red a partir del prefijo xpub/tpub del
    descriptor — `network` debe coincidir con la red usada al construir el
    descriptor (MAINNET por default) o el string de dirección resultante
    tendrá el prefijo bech32/base58 equivocado (bc1... en vez de tb1...)
    aunque la clave/script subyacente sea correcta."""
    d = Descriptor.from_string(descriptor_str)
    return d.derive(index).address(network=network)


def verify_checksum(descriptor_str: str) -> bool:
    """True si el descriptor trae un checksum BIP-380 y coincide."""
    if "#" not in descriptor_str:
        return False
    body, provided = descriptor_str.split("#", 1)
    return provided == _checksum.checksum(body)


def add_checksum(descriptor_no_checksum: str) -> str:
    """Añade el checksum BIP-380 a un descriptor que todavía no lo tiene."""
    return _checksum.add_checksum(descriptor_no_checksum)
