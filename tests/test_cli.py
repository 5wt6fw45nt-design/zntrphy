"""Tests del harness CLI (keygen.cli) — smoke tests end-to-end de los
subcomandos, invocando main() directamente y capturando stdout/stderr."""
import json

import pytest

from keygen import cli


def run(monkeypatch, capsys, argv, stdin_text=None):
    if stdin_text is not None:
        import io

        monkeypatch.setattr("sys.stdin", io.StringIO(stdin_text))
    exit_code = cli.main(argv)
    captured = capsys.readouterr()
    return exit_code, captured.out, captured.err


def test_mnemonic_new_and_validate(monkeypatch, capsys):
    code, out, _ = run(monkeypatch, capsys, ["mnemonic-new", "--words", "12"])
    assert code == 0
    mnemonic = out.strip()
    assert len(mnemonic.split()) == 12

    code, out, _ = run(monkeypatch, capsys, ["mnemonic-validate", "--mnemonic", mnemonic])
    assert code == 0
    assert out.strip() == "valido"


def test_mnemonic_validate_invalid(monkeypatch, capsys):
    code, out, _ = run(
        monkeypatch, capsys, ["mnemonic-validate", "--mnemonic", "not a real mnemonic at all"]
    )
    assert code == 1
    assert "INVALIDO" in out


def test_mnemonic_reads_from_stdin_when_flag_omitted(monkeypatch, capsys):
    code, out, _ = run(monkeypatch, capsys, ["mnemonic-new", "--words", "12"])
    mnemonic = out.strip()
    code, out, _ = run(monkeypatch, capsys, ["mnemonic-validate"], stdin_text=mnemonic + "\n")
    assert code == 0
    assert out.strip() == "valido"


def test_singlesig_descriptors_testnet(monkeypatch, capsys):
    _, out, _ = run(monkeypatch, capsys, ["mnemonic-new", "--words", "12"])
    mnemonic = out.strip()

    code, out, _ = run(
        monkeypatch,
        capsys,
        ["singlesig-descriptors", "--mnemonic", mnemonic, "--testnet"],
    )
    assert code == 0
    data = json.loads(out)
    assert data["account_xpub"].startswith("tpub")
    assert data["receive"].startswith("wpkh([")

    code, out, _ = run(
        monkeypatch,
        capsys,
        ["singlesig-address", "--descriptor", data["receive"], "--index", "0", "--testnet"],
    )
    assert code == 0
    assert out.strip().startswith("tb1")


def test_multisig_coordinator_flow(monkeypatch, capsys, tmp_path):
    mnemonics = []
    for _ in range(2):
        _, out, _ = run(monkeypatch, capsys, ["mnemonic-new", "--words", "12"])
        mnemonics.append(out.strip())

    cosigner_paths = []
    for i, mnemonic in enumerate(mnemonics):
        code, out, _ = run(
            monkeypatch,
            capsys,
            ["multisig-cosigner", "--mnemonic", mnemonic, "--testnet"],
        )
        assert code == 0
        data = json.loads(out)
        assert data["account_xpub"].startswith("tpub")
        path = tmp_path / f"cosigner{i}.json"
        path.write_text(out)
        cosigner_paths.append(str(path))

    code, out, _ = run(
        monkeypatch, capsys, ["multisig-assemble", "--m", "2", *cosigner_paths]
    )
    assert code == 0
    data = json.loads(out)
    assert data["m"] == 2 and data["n"] == 2
    assert data["receive"].startswith("wsh(sortedmulti(2,")

    code, out, _ = run(
        monkeypatch,
        capsys,
        ["multisig-address", "--descriptor", data["receive"], "--index", "0", "--testnet"],
    )
    assert code == 0
    assert out.strip().startswith("tb1")


def test_multisig_convenience_mode(monkeypatch, capsys):
    code, out, err = run(
        monkeypatch,
        capsys,
        ["multisig-convenience", "--m", "2", "--n", "3", "--words", "12", "--testnet"],
    )
    assert code == 0
    assert "ADVERTENCIA" in err
    data = json.loads(out)
    assert len(data["mnemonics"]) == 3
    assert len(data["cosigners"]) == 3
    assert data["descriptors"]["m"] == 2 and data["descriptors"]["n"] == 3


def test_multisig_assemble_rejects_m_greater_than_n(monkeypatch, capsys, tmp_path):
    mnemonics = []
    for _ in range(2):
        _, out, _ = run(monkeypatch, capsys, ["mnemonic-new", "--words", "12"])
        mnemonics.append(out.strip())
    cosigner_paths = []
    for i, mnemonic in enumerate(mnemonics):
        _, out, _ = run(monkeypatch, capsys, ["multisig-cosigner", "--mnemonic", mnemonic])
        path = tmp_path / f"cosigner{i}.json"
        path.write_text(out)
        cosigner_paths.append(str(path))
    code, out, err = run(monkeypatch, capsys, ["multisig-assemble", "--m", "3", *cosigner_paths])
    assert code == 1
    assert "Error" in err


def test_mnemonic_new_with_dice_supplement(monkeypatch, capsys):
    code, out, _ = run(
        monkeypatch,
        capsys,
        ["mnemonic-new", "--words", "12", "--dice", "1,2,3,4,5,6" * 10],
    )
    assert code == 0
    mnemonic = out.strip()
    assert len(mnemonic.split()) == 12

    code, out, _ = run(monkeypatch, capsys, ["mnemonic-validate", "--mnemonic", mnemonic])
    assert code == 0
    assert out.strip() == "valido"


def test_build_parser_requires_subcommand():
    parser = cli.build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args([])


def test_export_decrypt_roundtrip(monkeypatch, capsys, tmp_path):
    from keygen.crypto_at_rest import cipher as core_cipher

    payload = {"tipo": "singlesig", "mnemonic": "palabra1 palabra2", "nota": "prueba"}
    plaintext = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    envelope = core_cipher.encrypt(plaintext, "mi-pin-de-prueba")

    export_path = tmp_path / "export.zntrphy.json"
    export_path.write_text(json.dumps(envelope))

    monkeypatch.setattr("getpass.getpass", lambda prompt="": "mi-pin-de-prueba")
    code, out, _ = run(monkeypatch, capsys, ["export-decrypt", str(export_path)])
    assert code == 0
    assert json.loads(out) == payload


def test_export_decrypt_wrong_pin(monkeypatch, capsys, tmp_path):
    from keygen.crypto_at_rest import cipher as core_cipher

    envelope = core_cipher.encrypt(b'{"a": 1}', "pin-correcto")
    export_path = tmp_path / "export.zntrphy.json"
    export_path.write_text(json.dumps(envelope))

    monkeypatch.setattr("getpass.getpass", lambda prompt="": "pin-incorrecto")
    code, out, err = run(monkeypatch, capsys, ["export-decrypt", str(export_path)])
    assert code == 1
    assert "Error" in err


def test_last_word_flag(monkeypatch, capsys):
    words = " ".join(["abandon"] * 23)
    code, out, _ = run(monkeypatch, capsys, ["last-word", "--words", words])
    assert code == 0
    candidates = json.loads(out)
    assert len(candidates) == 8
    assert "art" in candidates


def test_last_word_stdin(monkeypatch, capsys):
    words = " ".join(["abandon"] * 23)
    code, out, _ = run(monkeypatch, capsys, ["last-word"], stdin_text=words + "\n")
    assert code == 0
    candidates = json.loads(out)
    assert "art" in candidates


def test_last_word_invalid_count(monkeypatch, capsys):
    words = " ".join(["abandon"] * 22)
    code, out, err = run(monkeypatch, capsys, ["last-word", "--words", words])
    assert code == 1
    assert "Error" in err
