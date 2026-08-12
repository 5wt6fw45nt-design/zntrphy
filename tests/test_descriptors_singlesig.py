"""Tests de descriptors single-sig (BIP-380) y del cálculo de checksum.

El descriptor wpkh de este test se generó a partir de la semilla del vector
oficial BIP32 #1 (ver test_vectors_bip32.py) derivando m/84h/0h/0h, y las
direcciones resultantes se cross-validaron de forma independiente con
`bip_utils` (Bip84.FromSeed(...).Purpose().Coin().Account(0)), que reporta
las mismas direcciones bc1... partiendo del mismo seed — una segunda
implementación completamente distinta llega al mismo resultado.
"""
import json
from pathlib import Path

from keygen.core import descriptors as desc
from keygen.core import hdkey as hk

VECTOR1_SEED_HEX = "000102030405060708090a0b0c0d0e0f"
CHECKSUM_VECTORS_PATH = (
    Path(__file__).parent.parent
    / "src"
    / "keygen"
    / "core"
    / "vectors"
    / "bip380_checksum_vectors.json"
)

# Direcciones cross-validadas independientemente con bip_utils (ver comentario arriba).
EXPECTED_RECEIVE_ADDR_0 = "bc1qpux3z758ulsxg69eptaakukraanqwtdxe5yy4c"
EXPECTED_RECEIVE_ADDR_1 = "bc1qytr8s7skf86x7ccl6wctal9hqrartu085r9mr5"


def test_bip380_official_checksum_example():
    with open(CHECKSUM_VECTORS_PATH) as f:
        vectors = json.load(f)["valid"]
    for v in vectors:
        full = desc.add_checksum(v["descriptor_no_checksum"])
        assert full == f"{v['descriptor_no_checksum']}#{v['checksum']}"


def _vector1_root():
    return hk.root_from_seed(bytes.fromhex(VECTOR1_SEED_HEX))


def test_build_singlesig_wpkh_descriptors():
    root = _vector1_root()
    result = desc.build_singlesig_descriptors(root)
    assert result.script_type == "wpkh"
    assert result.fingerprint == "3442193e"
    assert result.receive.startswith("wpkh([3442193e/84h/0h/0h]xpub")
    body, _, _ = result.receive.partition("#")
    assert body.endswith("/0/*)")
    assert desc.verify_checksum(result.receive) is True
    assert desc.verify_checksum(result.change) is True


def test_singlesig_addresses_match_independent_cross_check():
    root = _vector1_root()
    result = desc.build_singlesig_descriptors(root)
    addr0 = desc.derive_address(result.receive, 0)
    addr1 = desc.derive_address(result.receive, 1)
    assert addr0 == EXPECTED_RECEIVE_ADDR_0
    assert addr1 == EXPECTED_RECEIVE_ADDR_1


def test_receive_and_change_use_different_chains():
    root = _vector1_root()
    result = desc.build_singlesig_descriptors(root)
    receive_addr0 = desc.derive_address(result.receive, 0)
    change_addr0 = desc.derive_address(result.change, 0)
    assert receive_addr0 != change_addr0


def test_verify_checksum_detects_tampering():
    root = _vector1_root()
    result = desc.build_singlesig_descriptors(root)
    tampered = result.receive[:-1] + ("0" if result.receive[-1] != "0" else "1")
    assert desc.verify_checksum(tampered) is False


def test_sh_wpkh_and_pkh_script_types():
    root = _vector1_root()
    for script_type, path, prefix in [
        ("sh_wpkh", desc.BIP49_NESTED_SEGWIT_PATH, "sh(wpkh(["),
        ("pkh", desc.BIP44_LEGACY_PATH, "pkh(["),
    ]:
        result = desc.build_singlesig_descriptors(root, account_path=path, script_type=script_type)
        assert result.receive.startswith(prefix)
        assert desc.verify_checksum(result.receive) is True
        # No debe lanzar: el address debe poder derivarse sin error.
        desc.derive_address(result.receive, 0)


def test_unknown_script_type_rejected():
    import pytest

    root = _vector1_root()
    with pytest.raises(ValueError):
        desc.build_singlesig_descriptors(root, script_type="not_a_real_type")


def test_testnet_network_produces_tpub_and_matching_address():
    # Regresión: embit NO infiere la red a partir del prefijo xpub/tpub al
    # derivar direcciones — hay que pasar `network` explícitamente en cada
    # paso (serialización de la xpub Y derive_address), o el resultado es
    # una dirección con el prefijo bech32 equivocado (bc1... en vez de
    # tb1...) aunque la clave subyacente sea correcta.
    root = _vector1_root()
    mainnet_result = desc.build_singlesig_descriptors(root, network=hk.MAINNET)
    testnet_result = desc.build_singlesig_descriptors(root, network=hk.TESTNET)

    assert mainnet_result.account_xpub.startswith("xpub")
    assert testnet_result.account_xpub.startswith("tpub")
    assert mainnet_result.account_xpub != testnet_result.account_xpub

    mainnet_addr = desc.derive_address(mainnet_result.receive, 0, network=hk.MAINNET)
    testnet_addr = desc.derive_address(testnet_result.receive, 0, network=hk.TESTNET)
    assert mainnet_addr.startswith("bc1")
    assert testnet_addr.startswith("tb1")
