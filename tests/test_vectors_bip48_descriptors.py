"""Tests de multisig: motor de descriptors (cross-check contra Bitcoin Core)
y del módulo propio `keygen.core.multisig` (cosigners + ensamblado BIP48).

IMPORTANTE — alcance real de esta verificación (ver plan aprobado, sección
5): no existe un archivo de vectores oficiales para BIP48 como sí existe
para BIP32/39. Lo que se prueba aquí:

1. El motor de descriptors (embit) reproduce BYTE A BYTE los resultados del
   propio test suite de Bitcoin Core (`src/test/descriptor_tests.cpp`) para
   `sortedmulti`/`wsh` — una implementación completamente independiente de
   embit. Esto valida el ensamblado de descriptors y checksum.
2. `keygen.core.multisig` genera cosigners y ensambla descriptors de forma
   consistente e interoperable (mismo resultado sin importar el orden de
   entrada de los cosigners, gracias a `sortedmulti`).

Lo que esto NO reemplaza: la verificación de interoperabilidad real contra
Sparrow Wallet y Electrum en testnet (paso 12 del plan, pendiente antes de
vender el producto) — eso requiere las apps de escritorio reales y es un
paso de QA manual, no algo que este test automatizado pueda cubrir.
"""
import json
from pathlib import Path

import pytest
from embit.descriptor.descriptor import Descriptor

from keygen.core import hdkey as hk
from keygen.core import mnemonic as km
from keygen.core import multisig as ms
from keygen.core import seed as sd

VECTORS_PATH = (
    Path(__file__).parent.parent
    / "src"
    / "keygen"
    / "core"
    / "vectors"
    / "bitcoincore_multisig_descriptor_vectors.json"
)


def load_vectors():
    with open(VECTORS_PATH) as f:
        return json.load(f)


VECTORS = load_vectors()


def test_sortedmulti_is_order_independent_vs_bitcoin_core():
    v = VECTORS["sortedmulti_order_independence"]
    for key in ("descriptor_a", "descriptor_b"):
        d = Descriptor.from_string(f"sh({v[key]})")
        redeem = d.redeem_script().data.hex()
        assert redeem == v["expected_script_hex"], key


def test_wsh_sortedmulti_matches_bitcoin_core_normalization_and_scripts():
    v = VECTORS["wsh_sortedmulti_xprv"]
    d = Descriptor.from_string(v["descriptor_with_xprv"])
    assert d.to_public().to_string() == v["normalized_descriptor_with_xpub"]
    for idx_str, expected_script in v["witness_scripts_by_index"].items():
        derived = d.derive(int(idx_str))
        assert derived.witness_script().data.hex() == expected_script


# --- Tests del módulo propio keygen.core.multisig ---


def _fresh_root():
    mnemonic = km.generate_mnemonic(24)
    return sd.root_key_from_mnemonic(mnemonic)


def test_bip48_path_recommended_default_is_native_segwit():
    assert ms.bip48_path("wsh") == "m/48h/0h/0h/2h"
    assert ms.bip48_path("sh_wsh") == "m/48h/0h/0h/1h"


def test_bip48_path_unknown_script_type_rejected():
    with pytest.raises(ValueError):
        ms.bip48_path("p2sh_legacy")


def test_generate_cosigner_info_exposes_only_public_data():
    root = _fresh_root()
    info = ms.generate_cosigner_info(root, script_type="wsh")
    assert info.derivation_path == "m/48h/0h/0h/2h"
    assert info.account_xpub.startswith("xpub")
    assert len(info.fingerprint) == 8
    fragment = info.to_descriptor_fragment()
    assert fragment == f"[{info.fingerprint}/48h/0h/0h/2h]{info.account_xpub}"


def test_assemble_multisig_2_of_3_coordinator_mode():
    roots = [_fresh_root() for _ in range(3)]
    cosigners = [ms.generate_cosigner_info(r, script_type="wsh") for r in roots]
    result = ms.assemble_multisig(2, cosigners)
    assert result.m == 2 and result.n == 3
    assert result.receive.startswith("wsh(sortedmulti(2,")
    # derive_address no debe lanzar y debe producir una dirección bech32 P2WSH válida.
    addr = ms.derive_address(result.receive, 0)
    assert addr.startswith("bc1")


def test_assemble_multisig_is_order_independent():
    roots = [_fresh_root() for _ in range(2)]
    cosigners = [ms.generate_cosigner_info(r, script_type="wsh") for r in roots]
    result_ab = ms.assemble_multisig(2, cosigners)
    result_ba = ms.assemble_multisig(2, list(reversed(cosigners)))
    addr_ab = ms.derive_address(result_ab.receive, 0)
    addr_ba = ms.derive_address(result_ba.receive, 0)
    assert addr_ab == addr_ba  # sortedmulti: el orden de entrada no debe importar


def test_assemble_multisig_rejects_m_greater_than_n():
    roots = [_fresh_root() for _ in range(2)]
    cosigners = [ms.generate_cosigner_info(r, script_type="wsh") for r in roots]
    with pytest.raises(ValueError):
        ms.assemble_multisig(3, cosigners)


def test_assemble_multisig_rejects_mixed_script_types():
    root_a, root_b = _fresh_root(), _fresh_root()
    cosigner_wsh = ms.generate_cosigner_info(root_a, script_type="wsh")
    cosigner_sh_wsh = ms.generate_cosigner_info(root_b, script_type="sh_wsh")
    with pytest.raises(ValueError):
        ms.assemble_multisig(2, [cosigner_wsh, cosigner_sh_wsh])


def test_convenience_mode_generates_n_mnemonics_and_valid_descriptor():
    result = ms.generate_convenience_multisig(m=2, n=3, word_count=12)
    assert len(result.mnemonics) == 3
    assert len(result.cosigners) == 3
    for mnemonic in result.mnemonics:
        assert km.validate_mnemonic(mnemonic)
    assert result.descriptors.m == 2
    assert result.descriptors.n == 3
    addr = ms.derive_address(result.descriptors.receive, 0)
    assert addr.startswith("bc1")


def test_convenience_mode_mnemonics_are_all_distinct():
    result = ms.generate_convenience_multisig(m=2, n=3, word_count=12)
    assert len(set(result.mnemonics)) == 3


def test_convenience_mode_rejects_m_greater_than_n():
    with pytest.raises(ValueError):
        ms.generate_convenience_multisig(m=4, n=3)


def test_sh_wsh_nested_multisig_produces_p2sh_address():
    roots = [_fresh_root() for _ in range(2)]
    cosigners = [ms.generate_cosigner_info(r, script_type="sh_wsh") for r in roots]
    result = ms.assemble_multisig(2, cosigners)
    addr = ms.derive_address(result.receive, 0)
    assert addr.startswith("3")  # P2SH mainnet


def test_assemble_multisig_rejects_duplicate_cosigners():
    # Regresión: antes de este fix, pasar el mismo cosigner dos veces (ej.
    # un error de copiar/pegar en la pantalla coordinadora) se aceptaba
    # silenciosamente y producía un multisig degenerado con la misma clave
    # repetida.
    root = _fresh_root()
    cosigner = ms.generate_cosigner_info(root, script_type="wsh")
    other = ms.generate_cosigner_info(_fresh_root(), script_type="wsh")
    with pytest.raises(ValueError):
        ms.assemble_multisig(2, [cosigner, cosigner])
    # Con un tercer cosigner distinto en la mezcla, sigue debiendo fallar.
    with pytest.raises(ValueError):
        ms.assemble_multisig(2, [cosigner, cosigner, other])


def test_multisig_testnet_network_produces_tpub_and_matching_address():
    # Regresión: mismo problema que en single-sig — network hay que pasarlo
    # explícitamente tanto al generar la info del cosigner como al derivar
    # la dirección final.
    roots = [_fresh_root() for _ in range(2)]
    mainnet_cosigners = [
        ms.generate_cosigner_info(r, script_type="wsh", network=hk.MAINNET) for r in roots
    ]
    testnet_cosigners = [
        ms.generate_cosigner_info(r, script_type="wsh", network=hk.TESTNET) for r in roots
    ]
    assert all(c.account_xpub.startswith("xpub") for c in mainnet_cosigners)
    assert all(c.account_xpub.startswith("tpub") for c in testnet_cosigners)

    mainnet_result = ms.assemble_multisig(2, mainnet_cosigners)
    testnet_result = ms.assemble_multisig(2, testnet_cosigners)
    mainnet_addr = ms.derive_address(mainnet_result.receive, 0, network=hk.MAINNET)
    testnet_addr = ms.derive_address(testnet_result.receive, 0, network=hk.TESTNET)
    assert mainnet_addr.startswith("bc1")
    assert testnet_addr.startswith("tb1")
