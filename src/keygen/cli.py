"""Harness CLI headless sobre el núcleo criptográfico (`keygen.core`).

Propósito: poder ejercitar y verificar todo el pipeline (mnemonic -> semilla
-> claves -> descriptors single-sig/multisig -> direcciones) desde la línea
de comandos, sin tkinter de por medio — útil para pruebas de interoperabilidad
(ej. generar un descriptor testnet para importarlo en Sparrow/Electrum) y
para depuración. Esta CLI es una herramienta de desarrollo/QA interna, no la
interfaz pensada para el comprador final (esa es la GUI en español, ver
`keygen.gui`).

ADVERTENCIA DE SEGURIDAD: pasar un mnemonic real como argumento de línea de
comandos (`--mnemonic`) lo deja visible en el historial de la shell y en la
lista de procesos del sistema. Úsalo solo con semillas de prueba/testnet. La
alternativa más segura, y la que soporta también esta CLI, es no pasar
`--mnemonic` y escribir el mnemonic por stdin cuando se solicite.
"""
from __future__ import annotations

import argparse
import getpass
import json
import sys

from .core import descriptors as _descriptors
from .core import entropy as _entropy
from .core import hdkey as _hdkey
from .core import mnemonic as _mnemonic
from .core import multisig as _multisig
from .core import seed as _seed
from .crypto_at_rest import cipher as _cipher

NETWORKS = {"mainnet": _hdkey.MAINNET, "testnet": _hdkey.TESTNET}


def _read_mnemonic(args) -> str:
    if args.mnemonic:
        return args.mnemonic.strip()
    sys.stderr.write("Mnemonic (stdin, una línea): ")
    sys.stderr.flush()
    return sys.stdin.readline().strip()


def _network(args):
    return NETWORKS["testnet"] if args.testnet else NETWORKS["mainnet"]


def _cmd_mnemonic_new(args):
    supplement = None
    if args.dice:
        supplement = _entropy.dice_rolls_to_bytes(args.dice)
    mnemonic = _mnemonic.generate_mnemonic(args.words, supplement=supplement)
    print(mnemonic)


def _cmd_mnemonic_validate(args):
    mnemonic = _read_mnemonic(args)
    valid = _mnemonic.validate_mnemonic(mnemonic)
    print("valido" if valid else "INVALIDO")
    return 0 if valid else 1


def _cmd_singlesig_descriptors(args):
    mnemonic = _read_mnemonic(args)
    root = _seed.root_key_from_mnemonic(mnemonic, passphrase=args.passphrase or "")
    result = _descriptors.build_singlesig_descriptors(
        root, script_type=args.script_type, network=_network(args)
    )
    print(json.dumps(result.__dict__, indent=2, ensure_ascii=False))


def _cmd_singlesig_address(args):
    addr = _descriptors.derive_address(args.descriptor, args.index, network=_network(args))
    print(addr)


def _cmd_multisig_cosigner(args):
    mnemonic = _read_mnemonic(args)
    root = _seed.root_key_from_mnemonic(mnemonic, passphrase=args.passphrase or "")
    info = _multisig.generate_cosigner_info(
        root, account=args.account, script_type=args.script_type, network=_network(args)
    )
    print(json.dumps(info.__dict__, indent=2, ensure_ascii=False))


def _cmd_multisig_assemble(args):
    cosigners = []
    for path in args.cosigner_json:
        with open(path) as f:
            data = json.load(f)
        cosigners.append(_multisig.CosignerInfo(**data))
    result = _multisig.assemble_multisig(args.m, cosigners)
    print(json.dumps(result.__dict__, indent=2, ensure_ascii=False))


def _cmd_multisig_convenience(args):
    print(
        "ADVERTENCIA: modo conveniencia — todas las semillas se generan en esta"
        " misma ejecución. Solo usar si una sola persona controla todos los"
        " cosigners.",
        file=sys.stderr,
    )
    result = _multisig.generate_convenience_multisig(
        m=args.m,
        n=args.n,
        word_count=args.words,
        script_type=args.script_type,
        network=_network(args),
    )
    output = {
        "mnemonics": result.mnemonics,
        "cosigners": [c.__dict__ for c in result.cosigners],
        "descriptors": result.descriptors.__dict__,
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))


def _cmd_multisig_address(args):
    addr = _multisig.derive_address(args.descriptor, args.index, network=_network(args))
    print(addr)


def _cmd_last_word(args):
    words = args.words.split() if args.words else sys.stdin.readline().split()
    candidates = _mnemonic.compute_last_word_candidates(words)
    print(json.dumps(candidates, indent=2, ensure_ascii=False))


def _cmd_export_decrypt(args):
    with open(args.file, encoding="utf-8") as f:
        envelope = json.load(f)
    pin = getpass.getpass("PIN: ")
    plaintext = _cipher.decrypt(envelope, pin)
    print(plaintext.decode("utf-8"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="zntrphy-cli",
        description="Harness CLI de desarrollo/QA para el núcleo de ZNTRPHY.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("mnemonic-new", help="Genera un mnemonic BIP39 nuevo")
    p.add_argument("--words", type=int, default=24, choices=sorted(_mnemonic.WORD_COUNT_TO_ENTROPY_BYTES))
    p.add_argument("--dice", help="Tiradas de dado (dígitos 1-6) como entropía suplementaria")
    p.set_defaults(func=_cmd_mnemonic_new)

    p = sub.add_parser("mnemonic-validate", help="Valida un mnemonic BIP39")
    p.add_argument("--mnemonic")
    p.set_defaults(func=_cmd_mnemonic_validate)

    p = sub.add_parser("singlesig-descriptors", help="Descriptors single-sig de una semilla")
    p.add_argument("--mnemonic")
    p.add_argument("--passphrase", default="")
    p.add_argument("--script-type", default="wpkh", choices=["wpkh", "sh_wpkh", "pkh"])
    p.add_argument("--testnet", action="store_true")
    p.set_defaults(func=_cmd_singlesig_descriptors)

    p = sub.add_parser("singlesig-address", help="Dirección para un índice de un descriptor")
    p.add_argument("--descriptor", required=True)
    p.add_argument("--index", type=int, default=0)
    p.add_argument("--testnet", action="store_true")
    p.set_defaults(func=_cmd_singlesig_address)

    p = sub.add_parser(
        "multisig-cosigner", help="Info pública de UN cosigner (modo coordinador)"
    )
    p.add_argument("--mnemonic")
    p.add_argument("--passphrase", default="")
    p.add_argument("--account", type=int, default=0)
    p.add_argument("--script-type", default="wsh", choices=["wsh", "sh_wsh"])
    p.add_argument("--testnet", action="store_true")
    p.set_defaults(func=_cmd_multisig_cosigner)

    p = sub.add_parser(
        "multisig-assemble", help="Ensambla el descriptor a partir de N cosigners (JSON)"
    )
    p.add_argument("--m", type=int, required=True)
    p.add_argument("cosigner_json", nargs="+", help="Archivos JSON de multisig-cosigner")
    p.set_defaults(func=_cmd_multisig_assemble)

    p = sub.add_parser(
        "multisig-convenience", help="Modo conveniencia: genera N semillas y ensambla"
    )
    p.add_argument("--m", type=int, required=True)
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--words", type=int, default=24, choices=sorted(_mnemonic.WORD_COUNT_TO_ENTROPY_BYTES))
    p.add_argument("--script-type", default="wsh", choices=["wsh", "sh_wsh"])
    p.add_argument("--testnet", action="store_true")
    p.set_defaults(func=_cmd_multisig_convenience)

    p = sub.add_parser("multisig-address", help="Dirección para un índice de un descriptor multisig")
    p.add_argument("--descriptor", required=True)
    p.add_argument("--index", type=int, default=0)
    p.add_argument("--testnet", action="store_true")
    p.set_defaults(func=_cmd_multisig_address)

    p = sub.add_parser(
        "last-word",
        help="Calcula las palabras finales válidas (checksum) dadas N-1 palabras",
    )
    p.add_argument(
        "--words",
        help="N-1 palabras separadas por espacio (11/14/17/20/23). Si se omite, se leen por stdin.",
    )
    p.set_defaults(func=_cmd_last_word)

    p = sub.add_parser(
        "export-decrypt",
        help="Descifra un archivo de exportación (.zntrphy.json) y muestra su contenido",
    )
    p.add_argument("file", help="Ruta al archivo exportado desde la GUI")
    p.set_defaults(func=_cmd_export_decrypt)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = args.func(args)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return result or 0


if __name__ == "__main__":
    raise SystemExit(main())
