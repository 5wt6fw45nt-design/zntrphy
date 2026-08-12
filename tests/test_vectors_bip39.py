"""Vectores oficiales BIP39 (conjunto Trezor/python-mnemonic, wordlist inglesa).

Fuente: https://github.com/trezor/python-mnemonic/blob/master/vectors.json
Cada vector es [entropy_hex, mnemonic, seed_hex, xprv]. La passphrase usada
para derivar el seed/xprv en estos vectores es la cadena fija "TREZOR".
"""
import json
from pathlib import Path

import pytest

from keygen.core import mnemonic as km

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
        data = json.load(f)
    return data["english"]


VECTORS = load_vectors()


def test_vectors_loaded():
    assert len(VECTORS) == 24


@pytest.mark.parametrize("entropy_hex,expected_mnemonic,seed_hex,_xprv", VECTORS)
def test_entropy_to_mnemonic(entropy_hex, expected_mnemonic, seed_hex, _xprv):
    entropy = bytes.fromhex(entropy_hex)
    from embit import bip39 as _bip39

    mnemonic = _bip39.mnemonic_from_bytes(entropy, wordlist=km.WORDLIST)
    assert mnemonic == expected_mnemonic


@pytest.mark.parametrize("entropy_hex,expected_mnemonic,seed_hex,_xprv", VECTORS)
def test_mnemonic_to_entropy_roundtrip(entropy_hex, expected_mnemonic, seed_hex, _xprv):
    entropy = km.mnemonic_to_entropy(expected_mnemonic)
    assert entropy == bytes.fromhex(entropy_hex)


@pytest.mark.parametrize("entropy_hex,expected_mnemonic,seed_hex,_xprv", VECTORS)
def test_mnemonic_is_valid(entropy_hex, expected_mnemonic, seed_hex, _xprv):
    assert km.validate_mnemonic(expected_mnemonic) is True


@pytest.mark.parametrize("entropy_hex,expected_mnemonic,seed_hex,_xprv", VECTORS)
def test_mnemonic_to_seed_with_trezor_passphrase(
    entropy_hex, expected_mnemonic, seed_hex, _xprv
):
    seed = km.mnemonic_to_seed(expected_mnemonic, passphrase=TREZOR_PASSPHRASE)
    assert seed.hex() == seed_hex


def test_invalid_checksum_rejected():
    # Cambiar la última palabra de un mnemonic válido debe romper el checksum.
    valid = VECTORS[0][1]
    words = valid.split()
    # "about" -> "above" es una palabra válida de la wordlist pero rompe el checksum.
    words[-1] = "above" if words[-1] != "above" else "about"
    tampered = " ".join(words)
    assert km.validate_mnemonic(tampered) is False
    with pytest.raises(ValueError):
        km.mnemonic_to_entropy(tampered)


def test_unknown_word_rejected():
    bad = "abandon " * 11 + "notaword"
    assert km.validate_mnemonic(bad.strip()) is False


@pytest.mark.parametrize("word_count,n_bytes", sorted(km.WORD_COUNT_TO_ENTROPY_BYTES.items()))
def test_generate_mnemonic_word_counts(word_count, n_bytes):
    mnemonic = km.generate_mnemonic(word_count)
    assert len(mnemonic.split()) == word_count
    assert km.validate_mnemonic(mnemonic) is True


def test_generate_mnemonic_invalid_word_count():
    with pytest.raises(ValueError):
        km.generate_mnemonic(13)


def test_generate_mnemonic_is_random():
    # Dos generaciones independientes no deben coincidir (probabilidad ~0).
    a = km.generate_mnemonic(12)
    b = km.generate_mnemonic(12)
    assert a != b


def test_wordlist_hash_matches_official():
    import hashlib

    raw = km._WORDLIST_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == km.EXPECTED_WORDLIST_SHA256


class TestComputeLastWordCandidates:
    """`compute_last_word_candidates`: calculadora de última palabra por
    checksum (dadas N-1 palabras, calcula las palabras finales válidas)."""

    def test_all_abandon_24_words_includes_official_vector(self):
        # Vector oficial Trezor: 23x "abandon" + "art" es un mnemonic de 24
        # palabras válido (entropía 0x00*32). "art" debe estar entre los
        # candidatos calculados a partir de las primeras 23 palabras.
        words = ["abandon"] * 23
        candidates = km.compute_last_word_candidates(words)
        assert "art" in candidates

    def test_24_words_has_exactly_8_candidates(self):
        # 24 palabras = 256 bits de entropía + 8 bits de checksum. Con 23
        # palabras conocidas (253 bits), quedan 3 bits de entropía libres:
        # exactamente 2**3 = 8 finales válidos posibles, nunca más ni menos.
        words = ["abandon"] * 23
        candidates = km.compute_last_word_candidates(words)
        assert len(candidates) == 8

    @pytest.mark.parametrize(
        "n_minus_1,expected_count",
        [(11, 2**7), (14, 2**6), (17, 2**5), (20, 2**4), (23, 2**3)],
    )
    def test_candidate_count_for_every_valid_length(self, n_minus_1, expected_count):
        words = ["abandon"] * n_minus_1
        candidates = km.compute_last_word_candidates(words)
        assert len(candidates) == expected_count

    def test_every_candidate_produces_a_valid_full_mnemonic(self):
        # La comprobación más fuerte: cada candidato, pegado a las 23
        # palabras conocidas, debe pasar la validación de checksum real de
        # embit (independiente de la propia lógica de bits de esta función).
        words = ["abandon"] * 23
        for candidate in km.compute_last_word_candidates(words):
            full = " ".join(words + [candidate])
            assert km.validate_mnemonic(full) is True

    def test_words_not_in_candidates_fail_validation(self):
        # Control negativo: una palabra que no aparece entre los candidatos
        # calculados NO debe producir un mnemonic válido al pegarla.
        words = ["abandon"] * 23
        candidates = set(km.compute_last_word_candidates(words))
        for word in ("abandon", "zoo", "about"):
            if word not in candidates:
                full = " ".join(words + [word])
                assert km.validate_mnemonic(full) is False
                break
        else:
            pytest.fail("no se encontró una palabra de control fuera de los candidatos")

    def test_accepts_uppercase_and_whitespace(self):
        words = [" Abandon "] * 23
        candidates = km.compute_last_word_candidates(words)
        assert "art" in candidates

    def test_rejects_invalid_word_count(self):
        with pytest.raises(ValueError):
            km.compute_last_word_candidates(["abandon"] * 22)

    def test_rejects_unknown_word(self):
        with pytest.raises(ValueError):
            km.compute_last_word_candidates(["abandon"] * 22 + ["notaword"])

    def test_candidates_sorted_and_unique(self):
        words = ["abandon"] * 23
        candidates = km.compute_last_word_candidates(words)
        assert candidates == sorted(candidates)
        assert len(candidates) == len(set(candidates))
