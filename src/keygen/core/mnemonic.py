"""Generación y validación de mnemonics BIP39.

Usa el algoritmo de embit (`embit.bip39`) para la conversión entropía<->mnemonic
y el cálculo/verificación de checksum, pero siempre con la wordlist vendorizada
en `core/wordlists/english.txt` (verificada por hash contra la fuente oficial
bitcoin/bips, ver tests/test_vectors_bip39.py), no con la copia interna de la
librería. Esto permite auditar y fijar la wordlist de forma independiente de
la versión de embit instalada.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from embit import bip39 as _bip39

from . import entropy as _entropy

_WORDLIST_PATH = Path(__file__).parent / "wordlists" / "english.txt"

# SHA-256 de la wordlist oficial BIP39 en inglés (bitcoin/bips, bip-0039/english.txt),
# verificado en esta sesión de desarrollo contra la fuente oficial. Si este hash
# no coincide al cargar, algo corrompió o alteró el archivo vendorizado.
EXPECTED_WORDLIST_SHA256 = (
    "2f5eed53a4727b4bf8880d8f3f199efc90e58503646d9ff8eff3a2ed3b24dbda"
)

# Palabras válidas para el número de palabras del mnemonic (BIP39: 12/15/18/21/24
# palabras <-> 128/160/192/224/256 bits de entropía).
WORD_COUNT_TO_ENTROPY_BYTES = {12: 16, 15: 20, 18: 24, 21: 28, 24: 32}


def _load_wordlist() -> list[str]:
    raw = _WORDLIST_PATH.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_WORDLIST_SHA256:
        raise RuntimeError(
            "La wordlist BIP39 vendorizada no coincide con el hash esperado "
            f"(esperado {EXPECTED_WORDLIST_SHA256}, obtenido {digest}). "
            "No continuar: el archivo pudo haber sido alterado."
        )
    words = raw.decode("utf-8").splitlines()
    if len(words) != 2048:
        raise RuntimeError(f"La wordlist debe tener 2048 palabras, tiene {len(words)}")
    return words


WORDLIST: list[str] = _load_wordlist()
WORD_TO_INDEX: dict[str, int] = {word: i for i, word in enumerate(WORDLIST)}


def generate_mnemonic(word_count: int, supplement: bytes | None = None) -> str:
    """Genera un mnemonic BIP39 nuevo de `word_count` palabras (12/15/18/21/24).

    La entropía viene del CSPRNG del sistema, opcionalmente mezclada (XOR) con
    `supplement` (entropía suplementaria del usuario: dados, jitter de mouse)."""
    if word_count not in WORD_COUNT_TO_ENTROPY_BYTES:
        raise ValueError(
            f"word_count debe ser uno de {sorted(WORD_COUNT_TO_ENTROPY_BYTES)}"
        )
    n_bytes = WORD_COUNT_TO_ENTROPY_BYTES[word_count]
    raw = _entropy.generate_csprng_entropy(n_bytes)
    mixed = _entropy.mix_entropy(raw, supplement)
    return _bip39.mnemonic_from_bytes(mixed, wordlist=WORDLIST)


def validate_mnemonic(mnemonic: str) -> bool:
    """True si el mnemonic tiene palabras válidas y checksum correcto."""
    return _bip39.mnemonic_is_valid(mnemonic, wordlist=WORDLIST)


def mnemonic_to_entropy(mnemonic: str) -> bytes:
    """Recupera los bytes de entropía originales de un mnemonic válido.

    Lanza ValueError si el mnemonic es inválido (palabra desconocida o checksum
    incorrecto)."""
    return _bip39.mnemonic_to_bytes(mnemonic, wordlist=WORDLIST)


def mnemonic_to_seed(mnemonic: str, passphrase: str = "") -> bytes:
    """Deriva la semilla de 64 bytes (BIP39) a partir del mnemonic + passphrase
    opcional (la "palabra 25"). No valida el mnemonic aquí si ya fue validado
    antes; usar validate_mnemonic()/mnemonic_to_entropy() para verificar."""
    return _bip39.mnemonic_to_seed(mnemonic, password=passphrase, wordlist=WORDLIST)


def compute_last_word_candidates(words: list[str]) -> list[str]:
    """Calcula todas las palabras finales válidas (checksum BIP39 correcto)
    que completan las primeras `len(words)` palabras de un mnemonic.

    `words` debe tener longitud N-1 para algún N válido (12/15/18/21/24), es
    decir 11/14/17/20/23 palabras. Por ejemplo, con 23 palabras (para
    completar un mnemonic de 24), la última palabra aporta 3 bits de
    entropía todavía libres más 8 bits de checksum (que dependen de los
    256 bits de entropía completos, incluidos esos 3 bits libres): por eso
    existen exactamente 8 finales válidos, nunca uno solo ni infinitos.

    Esta función NO genera ni recupera entropía nueva por sí sola: asume que
    las palabras dadas ya vienen de una fuente de entropía real (dados
    físicos, otra ejecución de esta misma app, etc.). Sirve para completar
    el checksum de una semilla que el usuario ya generó por su cuenta, no
    para adivinar ni "romper" la semilla de otra persona: sin conocer ya
    las N-1 palabras reales y correctas, esta función no sirve de nada.

    Lanza ValueError si la cantidad de palabras no es N-1 para ningún N
    válido, o si alguna palabra no pertenece a la wordlist BIP39.
    """
    n = len(words) + 1
    if n not in WORD_COUNT_TO_ENTROPY_BYTES:
        valid_counts = sorted(c - 1 for c in WORD_COUNT_TO_ENTROPY_BYTES)
        raise ValueError(
            f"Se esperaban {valid_counts} palabras (N-1 de un largo de "
            f"mnemonic BIP39 válido), se recibieron {len(words)}"
        )

    indices = []
    for w in words:
        w_norm = w.strip().lower()
        if w_norm not in WORD_TO_INDEX:
            raise ValueError(f"'{w}' no es una palabra BIP39 válida")
        indices.append(WORD_TO_INDEX[w_norm])

    entropy_bytes_len = WORD_COUNT_TO_ENTROPY_BYTES[n]
    entropy_bits_len = entropy_bytes_len * 8
    checksum_bits_len = entropy_bits_len // 32

    known_bits = "".join(format(i, "011b") for i in indices)
    free_bits_len = entropy_bits_len - len(known_bits)
    assert free_bits_len + checksum_bits_len == 11

    candidates = []
    for free_val in range(2**free_bits_len):
        free_bits = format(free_val, f"0{free_bits_len}b")
        full_entropy = int(known_bits + free_bits, 2).to_bytes(entropy_bytes_len, "big")
        checksum_byte = hashlib.sha256(full_entropy).digest()[0]
        checksum_bits = format(checksum_byte, "08b")[:checksum_bits_len]
        last_word_index = int(free_bits + checksum_bits, 2)
        candidates.append(WORDLIST[last_word_index])

    return sorted(candidates)
