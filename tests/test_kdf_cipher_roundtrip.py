"""Tests de kdf.py + cipher.py: roundtrip, PIN incorrecto, manipulación."""
import base64
import json

import pytest

from keygen.crypto_at_rest import cipher, kdf, pin

PLAINTEXT = b'{"mnemonic": "abandon abandon ... about", "note": "dato de prueba"}'


def _flip_last_byte_b64(b64_str: str) -> str:
    """Voltea el último byte DECODIFICADO (no el último carácter de texto
    base64: por el padding de base64, cambiar un carácter cerca del final a
    veces no cambia ningún bit de los bytes reales, lo que haría este test
    flaky — decodificar, modificar bytes, y volver a codificar es la forma
    correcta de garantizar un cambio real)."""
    raw = bytearray(base64.b64decode(b64_str))
    raw[-1] ^= 0xFF
    return base64.b64encode(bytes(raw)).decode("ascii")


def test_kdf_derive_key_deterministic_given_same_salt():
    salt = kdf.generate_salt()
    k1 = kdf.derive_key("mi-pin-de-prueba", salt)
    k2 = kdf.derive_key("mi-pin-de-prueba", salt)
    assert k1 == k2
    assert len(k1) == kdf.KEY_LENGTH


def test_kdf_different_salts_give_different_keys():
    k1 = kdf.derive_key("mismo-pin", kdf.generate_salt())
    k2 = kdf.derive_key("mismo-pin", kdf.generate_salt())
    assert k1 != k2


def test_kdf_different_pins_give_different_keys():
    salt = kdf.generate_salt()
    k1 = kdf.derive_key("pin-uno", salt)
    k2 = kdf.derive_key("pin-dos", salt)
    assert k1 != k2


def test_encrypt_decrypt_roundtrip():
    envelope = cipher.encrypt(PLAINTEXT, "correcto-caballo-bateria-grapadora")
    recovered = cipher.decrypt(envelope, "correcto-caballo-bateria-grapadora")
    assert recovered == PLAINTEXT


def test_envelope_is_json_serializable():
    envelope = cipher.encrypt(PLAINTEXT, "un-pin-cualquiera")
    # No debe lanzar: el envelope tiene que poder escribirse tal cual a un archivo .json
    serialized = json.dumps(envelope)
    envelope_roundtrip = json.loads(serialized)
    recovered = cipher.decrypt(envelope_roundtrip, "un-pin-cualquiera")
    assert recovered == PLAINTEXT


def test_wrong_pin_fails_closed():
    envelope = cipher.encrypt(PLAINTEXT, "pin-correcto-123")
    with pytest.raises(ValueError):
        cipher.decrypt(envelope, "pin-incorrecto-456")


def test_tampered_ciphertext_detected():
    envelope = cipher.encrypt(PLAINTEXT, "un-pin-cualquiera")
    tampered = dict(envelope)
    tampered["ciphertext"] = _flip_last_byte_b64(tampered["ciphertext"])
    with pytest.raises(ValueError):
        cipher.decrypt(tampered, "un-pin-cualquiera")


def test_tampered_nonce_detected():
    envelope = cipher.encrypt(PLAINTEXT, "un-pin-cualquiera")
    tampered = dict(envelope)
    tampered["cipher"] = dict(tampered["cipher"])
    tampered["cipher"]["nonce"] = _flip_last_byte_b64(tampered["cipher"]["nonce"])
    with pytest.raises(ValueError):
        cipher.decrypt(tampered, "un-pin-cualquiera")


def test_tampered_salt_detected():
    envelope = cipher.encrypt(PLAINTEXT, "un-pin-cualquiera")
    tampered = dict(envelope)
    tampered["kdf"] = dict(tampered["kdf"])
    tampered["kdf"]["salt"] = _flip_last_byte_b64(tampered["kdf"]["salt"])
    with pytest.raises(ValueError):
        cipher.decrypt(tampered, "un-pin-cualquiera")


def test_tampered_kdf_params_detected():
    # Manipular iterations (ej. bajarlo para debilitar el KDF) debe romper
    # el tag de GCM porque los parámetros del KDF forman parte del AAD.
    envelope = cipher.encrypt(PLAINTEXT, "un-pin-cualquiera")
    tampered = dict(envelope)
    tampered["kdf"] = dict(tampered["kdf"])
    tampered["kdf"]["iterations"] = 1
    with pytest.raises(ValueError):
        cipher.decrypt(tampered, "un-pin-cualquiera")


def test_unknown_format_rejected():
    envelope = cipher.encrypt(PLAINTEXT, "un-pin-cualquiera")
    tampered = dict(envelope)
    tampered["format"] = "algun-formato-futuro-desconocido-v99"
    with pytest.raises(ValueError):
        cipher.decrypt(tampered, "un-pin-cualquiera")


def test_corrupt_envelope_missing_fields_rejected():
    with pytest.raises(ValueError):
        cipher.decrypt({"format": cipher.FORMAT_TAG}, "cualquier-pin")


def test_nonce_and_salt_unique_across_encryptions():
    e1 = cipher.encrypt(PLAINTEXT, "mismo-pin")
    e2 = cipher.encrypt(PLAINTEXT, "mismo-pin")
    assert e1["kdf"]["salt"] != e2["kdf"]["salt"]
    assert e1["cipher"]["nonce"] != e2["cipher"]["nonce"]
    assert e1["ciphertext"] != e2["ciphertext"]


# --- pin.py ---


def test_pin_validate_length_rejects_short():
    with pytest.raises(ValueError):
        pin.validate_length("abc")


def test_pin_validate_length_accepts_min_length():
    pin.validate_length("123456")  # no debe lanzar


def test_pin_is_weak_short_numeric():
    assert pin.is_weak("123456") is True


def test_pin_is_weak_false_for_long_or_mixed():
    assert pin.is_weak("correcto-caballo-bateria-grapadora") is False
    assert pin.is_weak("Abc123XYZ!") is False
