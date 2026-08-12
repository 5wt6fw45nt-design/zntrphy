"""Gate de seguridad: escaneo estático (AST) de todo `src/keygen/` que falla
si aparece un import de un módulo de red, en cualquier archivo.

Este es el artefacto que un comprador paranoico puede correr él mismo (o
pedirle a cualquiera que sepa Python) para verificar independientemente la
afirmación "esta app nunca se conecta a internet" — no hace falta confiar
en nuestra palabra. Ver también SECURITY.md para las formas adicionales de
verificar esto (bloquear la red a nivel de SO, Wireshark/Little Snitch/
OpenSnitch mientras corre el binario).

Complementa, no reemplaza: esto detecta imports estáticos y los casos más
obvios de import dinámico (`importlib.import_module("socket")`,
`__import__("socket")`) con un literal de cadena. No puede detectar código
que construya el nombre del módulo dinámicamente en tiempo de ejecución de
forma no trivial — para eso están las otras verificaciones (monitoreo de
red real, auditoría manual del código)."""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

SRC_ROOT = Path(__file__).parent.parent / "src" / "keygen"

BLOCKED_MODULES = {
    "socket",
    "ssl",
    "http",
    "http.client",
    "urllib",
    "urllib.request",
    "urllib2",
    "requests",
    "httpx",
    "aiohttp",
    "websocket",
    "websockets",
    "ftplib",
    "smtplib",
    "poplib",
    "imaplib",
    "telnetlib",
    "xmlrpc",
    "asyncore",
    "asynchat",
    "paramiko",
}


def _iter_py_files():
    return sorted(SRC_ROOT.rglob("*.py"))


def _top_level(module_name: str) -> str:
    return module_name.split(".")[0]


class NetworkImportFinder(ast.NodeVisitor):
    def __init__(self):
        self.violations: list[str] = []

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            top = _top_level(alias.name)
            if alias.name in BLOCKED_MODULES or top in BLOCKED_MODULES:
                self.violations.append(f"import {alias.name} (línea {node.lineno})")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        if node.module:
            top = _top_level(node.module)
            if node.module in BLOCKED_MODULES or top in BLOCKED_MODULES:
                self.violations.append(f"from {node.module} import ... (línea {node.lineno})")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        func = node.func
        func_name = None
        if isinstance(func, ast.Name):
            func_name = func.id
        elif isinstance(func, ast.Attribute):
            func_name = func.attr

        if func_name in ("import_module", "__import__") and node.args:
            first_arg = node.args[0]
            if isinstance(first_arg, ast.Constant) and isinstance(first_arg.value, str):
                top = _top_level(first_arg.value)
                if first_arg.value in BLOCKED_MODULES or top in BLOCKED_MODULES:
                    self.violations.append(
                        f"import dinámico de '{first_arg.value}' (línea {node.lineno})"
                    )
        self.generic_visit(node)


def _scan_file(path: Path) -> list[str]:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    finder = NetworkImportFinder()
    finder.visit(tree)
    return finder.violations


def test_src_root_exists_and_has_python_files():
    files = _iter_py_files()
    assert SRC_ROOT.is_dir()
    assert len(files) >= 10, "se esperaban más archivos .py bajo src/keygen"


@pytest.mark.parametrize("path", _iter_py_files(), ids=lambda p: str(p.relative_to(SRC_ROOT)))
def test_no_network_imports_in_file(path: Path):
    violations = _scan_file(path)
    assert not violations, (
        f"{path.relative_to(SRC_ROOT)} importa módulo(s) de red no permitidos: "
        f"{violations}"
    )


def test_finder_detects_direct_import():
    tree = ast.parse("import socket\n")
    finder = NetworkImportFinder()
    finder.visit(tree)
    assert finder.violations


def test_finder_detects_from_import():
    tree = ast.parse("from urllib.request import urlopen\n")
    finder = NetworkImportFinder()
    finder.visit(tree)
    assert finder.violations


def test_finder_detects_dynamic_import():
    tree = ast.parse("import importlib\nimportlib.import_module('requests')\n")
    finder = NetworkImportFinder()
    finder.visit(tree)
    assert finder.violations


def test_finder_ignores_unrelated_imports():
    tree = ast.parse("import json\nimport hashlib\nfrom dataclasses import dataclass\n")
    finder = NetworkImportFinder()
    finder.visit(tree)
    assert not finder.violations
