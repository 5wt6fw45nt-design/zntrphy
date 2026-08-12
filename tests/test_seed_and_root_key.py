"""Verifica el camino completo mnemonic -> seed (BIP39, passphrase "TREZOR")
-> clave HD raíz (BIP32), usando el campo xprv de los vectores oficiales
Trezor/python-mnemonic (el mismo archivo usado en test_vectors_bip39.py)."""
import json
from pathlib import Path

import pytest

from keygen.core import hdkey as hk
from keygen.core import seed as sd

VECTORS_PATH = (
    Path(__file__).parent.parent
    / "src"
    / "keygen"
    / "core"
    / "vectors"
    / "bip39_trezor_vectors.json"
)
TREZOR_PASSPHRASE = "TREZOR"


def load_vectors():
    with open(VECTORS_PATH) as f:
        return json.load(f)["english"]


VECTORS = load_vectors()


@pytest.mark.parametrize("entropy_hex,mnemonic,seed_hex,expected_xprv", VECTORS)
def test_mnemonic_to_root_xprv_end_to_end(entropy_hex, mnemonic, seed_hex, expected_xprv):
    root = sd.root_key_from_mnemonic(mnemonic, passphrase=TREZOR_PASSPHRASE)
    assert hk.to_xprv(root) == expected_xprv


def test_seed_from_mnemonic_rejects_invalid_mnemonic():
    with pytest.raises(ValueError):
        sd.seed_from_mnemonic("esto no es un mnemonic valido en absoluto para nada")


def test_different_passphrases_give_different_roots():
    mnemonic = VECTORS[0][1]
    root_a = sd.root_key_from_mnemonic(mnemonic, passphrase="")
    root_b = sd.root_key_from_mnemonic(mnemonic, passphrase="una passphrase distinta")
    assert hk.to_xprv(root_a) != hk.to_xprv(root_b)
