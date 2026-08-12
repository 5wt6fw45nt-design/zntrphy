"""Vectores oficiales BIP32 (bitcoin/bips, bip-0032.mediawiki, vectores 1-4).

Cubren derivación endurecida/no endurecida, índices grandes (2^31-1), y los
casos de "leading zeros" (vectores 3 y 4) que históricamente rompieron otras
implementaciones (bitpay/bitcore-lib#47, btcsuite/btcutil#172, iancoleman/bip39#58)
por truncar incorrectamente claves privadas/chain codes con byte inicial cero.
"""
import json
from pathlib import Path

import pytest

from keygen.core import hdkey as hk

VECTORS_PATH = (
    Path(__file__).parent.parent
    / "src"
    / "keygen"
    / "core"
    / "vectors"
    / "bip32_official_vectors.json"
)


def load_vectors():
    with open(VECTORS_PATH) as f:
        return json.load(f)["vectors"]


VECTORS = load_vectors()


def _flatten_cases():
    cases = []
    for vector in VECTORS:
        seed_hex = vector["seed_hex"]
        for node in vector["nodes"]:
            cases.append((vector["name"], seed_hex, node["path"], node["xprv"], node["xpub"]))
    return cases


CASES = _flatten_cases()


def test_vectors_loaded():
    assert len(VECTORS) == 4
    assert len(CASES) >= 15


@pytest.mark.parametrize("vector_name,seed_hex,path,expected_xprv,expected_xpub", CASES)
def test_bip32_derivation(vector_name, seed_hex, path, expected_xprv, expected_xpub):
    seed = bytes.fromhex(seed_hex)
    root = hk.root_from_seed(seed)
    node = hk.derive(root, path) if path != "m" else root
    assert hk.to_xprv(node) == expected_xprv, f"{vector_name} {path}: xprv mismatch"
    assert hk.to_xpub(node) == expected_xpub, f"{vector_name} {path}: xpub mismatch"


def test_fingerprint_is_4_bytes_hex():
    root = hk.root_from_seed(bytes.fromhex(VECTORS[0]["seed_hex"]))
    fp = hk.fingerprint_hex(root)
    assert len(fp) == 8
    bytes.fromhex(fp)  # no debe lanzar


def test_parse_path_hardened_notation():
    # "h" y "H" deben producir el mismo resultado (índice endurecido).
    assert hk.parse_path("m/48h/0h") == hk.parse_path("m/48H/0H")
