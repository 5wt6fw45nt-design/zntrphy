"""Multisig BIP48: modelo de cosigners y ensamblado de descriptors
`wsh(sortedmulti(...))` / `sh(wsh(sortedmulti(...)))`.

Dos modos de coordinación (ver plan aprobado):

1. **Modo coordinador (recomendado, default)**: cada ejecución de la app
   genera UN cosigner (`generate_cosigner_info`) y exporta solo su
   información pública (fingerprint + xpub + ruta) — nunca la semilla de
   otro cosigner. Una pantalla/función separada (`assemble_multisig`) toma
   la info pública de los N cosigners (obtenida en ejecuciones/máquinas
   separadas) y arma el descriptor conjunto. Así, ninguna ejecución/máquina
   ve más de una semilla — se preserva la propiedad de seguridad real del
   multisig.

2. **Modo conveniencia**: `generate_convenience_multisig` genera las N
   semillas en una sola corrida y arma el descriptor de una vez. Útil para
   que una sola persona arme p.ej. un 2-de-3 con sus propios tres
   dispositivos, pero si esto se usa para un multisig genuinamente entre
   varias personas distintas, una máquina/ejecución comprometida vería
   TODAS las semillas que generó, aunque sea transitoriamente. Debe
   mostrarse siempre con una advertencia explícita en la UI.

Camino de derivación: BIP48 `m/48h/{coin_type}h/{account}h/{script_type}h`,
script_type=2 (P2WSH nativo, el default recomendado por el propio BIP48) o
1 (P2SH-P2WSH anidado). No se soporta P2SH legacy (BIP48 no lo define; el
multisig legacy usa m/45', fuera de alcance de v1).
"""
from __future__ import annotations

from dataclasses import dataclass

from embit.descriptor.descriptor import Descriptor

from . import descriptors as _descriptors
from . import hdkey as _hdkey
from . import mnemonic as _mnemonic
from . import seed as _seed
from .hdkey import MAINNET

BIP48_SCRIPT_TYPE_INDEX = {"wsh": 2, "sh_wsh": 1}
COIN_TYPE_MAINNET = 0


@dataclass(frozen=True)
class CosignerInfo:
    """Información PÚBLICA de un cosigner — segura para compartir/exportar,
    nunca contiene material de clave privada."""

    fingerprint: str
    account_xpub: str
    derivation_path: str  # ej. "m/48h/0h/0h/2h"
    script_type: str  # "wsh" o "sh_wsh"

    def to_descriptor_fragment(self) -> str:
        origin = f"[{self.fingerprint}/{self.derivation_path[2:]}]"
        return f"{origin}{self.account_xpub}"


@dataclass(frozen=True)
class MultisigDescriptors:
    m: int
    n: int
    script_type: str
    receive: str
    change: str


def bip48_path(script_type: str, account: int = 0, coin_type: int = COIN_TYPE_MAINNET) -> str:
    if script_type not in BIP48_SCRIPT_TYPE_INDEX:
        raise ValueError(f"script_type debe ser uno de {list(BIP48_SCRIPT_TYPE_INDEX)}")
    idx = BIP48_SCRIPT_TYPE_INDEX[script_type]
    return f"m/48h/{coin_type}h/{account}h/{idx}h"


def generate_cosigner_info(
    root,
    account: int = 0,
    script_type: str = "wsh",
    coin_type: int = COIN_TYPE_MAINNET,
    network=MAINNET,
) -> CosignerInfo:
    """Deriva y devuelve SOLO la info pública de un cosigner (fingerprint +
    xpub de cuenta + ruta) a partir de su clave raíz. Esto es lo único que
    debe exportarse/compartirse en el modo coordinador.

    `network`: MAINNET (default) o TESTNET de `keygen.core.hdkey` — ver nota
    en `descriptors.build_singlesig_descriptors` sobre por qué existe."""
    path = bip48_path(script_type, account=account, coin_type=coin_type)
    account_key = _hdkey.derive(root, path)
    return CosignerInfo(
        fingerprint=_hdkey.fingerprint_hex(root),
        account_xpub=_hdkey.to_xpub(account_key, network=network),
        derivation_path=path,
        script_type=script_type,
    )


def _wrap_multisig(script_type: str, inner: str) -> str:
    if script_type == "wsh":
        return f"wsh({inner})"
    if script_type == "sh_wsh":
        return f"sh(wsh({inner}))"
    raise ValueError(f"script_type debe ser uno de {list(BIP48_SCRIPT_TYPE_INDEX)}")


def assemble_multisig(m: int, cosigners: list[CosignerInfo]) -> MultisigDescriptors:
    """Ensambla el descriptor multisig `m`-de-`n` (sortedmulti) a partir de
    la info pública de N cosigners. Esta es la función de la pantalla
    "coordinadora": nunca necesita ver ninguna semilla, solo la info pública
    ya derivada de cada cosigner (posiblemente en máquinas separadas)."""
    n = len(cosigners)
    if not (1 <= m <= n):
        raise ValueError(f"m debe cumplir 1 <= m <= n (m={m}, n={n})")
    script_types = {c.script_type for c in cosigners}
    if len(script_types) != 1:
        raise ValueError("Todos los cosigners deben usar el mismo script_type")
    script_type = script_types.pop()
    xpubs = [c.account_xpub for c in cosigners]
    if len(set(xpubs)) != n:
        raise ValueError(
            "Cosigners duplicados: dos o más cosigners tienen el mismo xpub. "
            "Cada cosigner del multisig debe venir de una semilla distinta."
        )

    receive_fragments = ",".join(f"{c.to_descriptor_fragment()}/0/*" for c in cosigners)
    change_fragments = ",".join(f"{c.to_descriptor_fragment()}/1/*" for c in cosigners)
    receive_raw = _wrap_multisig(script_type, f"sortedmulti({m},{receive_fragments})")
    change_raw = _wrap_multisig(script_type, f"sortedmulti({m},{change_fragments})")

    receive = _descriptors.add_checksum(receive_raw)
    change = _descriptors.add_checksum(change_raw)

    # Verificación: si embit no puede parsear el descriptor ensamblado,
    # es una señal de un descriptor mal formado — no entregarlo al usuario.
    Descriptor.from_string(receive)
    Descriptor.from_string(change)

    return MultisigDescriptors(m=m, n=n, script_type=script_type, receive=receive, change=change)


@dataclass(frozen=True)
class ConvenienceModeResult:
    mnemonics: list[str]
    """ADVERTENCIA: contiene las N semillas generadas en esta misma corrida.
    Solo debe usarse cuando una única persona/máquina de confianza controla
    todos los cosigners; nunca para repartir semillas entre partes que no
    deberían compartir la misma ejecución/máquina."""
    cosigners: list[CosignerInfo]
    descriptors: MultisigDescriptors


def generate_convenience_multisig(
    m: int,
    n: int,
    word_count: int = 24,
    account: int = 0,
    script_type: str = "wsh",
    coin_type: int = COIN_TYPE_MAINNET,
    network=MAINNET,
) -> ConvenienceModeResult:
    """MODO CONVENIENCIA: genera N semillas nuevas en esta misma ejecución y
    arma el descriptor multisig de una vez. Ver advertencia de seguridad en
    el docstring del módulo: esto expone todas las semillas a la misma
    máquina/proceso, aceptable solo si una única persona controla todos los
    cosigners (ej. sus propios N dispositivos)."""
    if not (1 <= m <= n):
        raise ValueError(f"m debe cumplir 1 <= m <= n (m={m}, n={n})")
    mnemonics = [_mnemonic.generate_mnemonic(word_count) for _ in range(n)]
    roots = [_seed.root_key_from_mnemonic(mn) for mn in mnemonics]
    cosigners = [
        generate_cosigner_info(
            root, account=account, script_type=script_type, coin_type=coin_type, network=network
        )
        for root in roots
    ]
    descriptors = assemble_multisig(m, cosigners)
    return ConvenienceModeResult(mnemonics=mnemonics, cosigners=cosigners, descriptors=descriptors)


def derive_address(descriptor_str: str, index: int, network=MAINNET) -> str:
    return _descriptors.derive_address(descriptor_str, index, network=network)
