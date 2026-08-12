"""Tests de la mezcla de entropía suplementaria (dados, jitter de mouse)."""
import math

from keygen.core import entropy as ent


def test_generate_csprng_entropy_length_and_uniqueness():
    a = ent.generate_csprng_entropy(32)
    b = ent.generate_csprng_entropy(32)
    assert len(a) == 32
    assert len(b) == 32
    assert a != b


def test_mix_entropy_no_supplement_is_identity():
    raw = ent.generate_csprng_entropy(32)
    assert ent.mix_entropy(raw, None) == raw
    assert ent.mix_entropy(raw, b"") == raw


def test_mix_entropy_changes_output():
    raw = ent.generate_csprng_entropy(32)
    mixed = ent.mix_entropy(raw, b"algun suplemento de dados")
    assert mixed != raw
    assert len(mixed) == len(raw)


def test_mix_entropy_all_zero_supplement_still_random():
    # Un suplemento adversarial (todo ceros) no debe degradar por debajo del
    # CSPRNG: el resultado sigue siendo raw XOR stretch(zeros), que es
    # determinístico dado el mismo raw pero no revela ni reduce la entropía
    # de raw ya que stretch(zeros) es un valor fijo conocido públicamente.
    raw = ent.generate_csprng_entropy(32)
    mixed = ent.mix_entropy(raw, b"\x00" * 32)
    assert len(mixed) == 32
    # XOR con un valor público fijo es una biyección: dos raws distintos
    # producen dos mixed distintos (no colisiona ni pierde entropía).
    raw2 = ent.generate_csprng_entropy(32)
    mixed2 = ent.mix_entropy(raw2, b"\x00" * 32)
    assert (raw == raw2) == (mixed == mixed2)


def test_mix_entropy_is_involution_style_xor():
    raw = ent.generate_csprng_entropy(16)
    supplement = b"dados: 1,4,6,2,3,5,6,1"
    stretched = ent._stretch(supplement, 16)
    mixed = ent.mix_entropy(raw, supplement)
    # XOR-ing again with the same stretched value must recover raw exactly.
    recovered = bytes(a ^ b for a, b in zip(mixed, stretched))
    assert recovered == raw


def test_stretch_deterministic_and_correct_length():
    supplement = b"abc"
    out1 = ent._stretch(supplement, 50)
    out2 = ent._stretch(supplement, 50)
    assert out1 == out2
    assert len(out1) == 50


def test_dice_entropy_bits():
    assert ent.dice_entropy_bits("") == 0
    bits = ent.dice_entropy_bits("123456")
    assert math.isclose(bits, 6 * math.log2(6))
    # Caracteres no válidos (espacios, comas) se ignoran, no cuentan de más.
    bits_with_junk = ent.dice_entropy_bits("1,2,3,4,5,6")
    assert math.isclose(bits_with_junk, bits)


def test_dice_rolls_to_bytes():
    assert ent.dice_rolls_to_bytes("") == b""
    result = ent.dice_rolls_to_bytes("1,2,3")
    assert result == bytes([1, 2, 3])


def test_mouse_events_to_bytes_length_scales_with_events():
    events = [(1.0, 2.0, 0.1), (3.0, 4.0, 0.2)]
    encoded = ent.mouse_events_to_bytes(events)
    assert len(encoded) == 2 * (4 + 4 + 8)


def test_mouse_events_to_bytes_empty():
    assert ent.mouse_events_to_bytes([]) == b""
