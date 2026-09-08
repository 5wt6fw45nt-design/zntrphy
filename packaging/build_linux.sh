#!/usr/bin/env bash
# Build de ZNTRPHY para Linux. Correr desde la raíz del repo:
#   bash packaging/build_linux.sh
#
# NOTA: escrito con la misma estructura que build_macos.sh. La instalación
# de dependencias y el test suite completo se verificaron en septiembre de
# 2026 en Linux x86_64 (Ubuntu 24.04) con Python 3.12 y 3.13 — todo pasa
# limpio en ambas versiones. Lo que NO se corrió end-to-end en esa
# verificación fue este script en sí (el empaquetado final con PyInstaller),
# así que revísalo igual antes de confiar en él para un release. En
# particular: tkinter en Linux suele necesitar el paquete del sistema
# `python3-tk` instalado aparte (no viene con pip) — en Ubuntu 24.04 ese
# paquete solo cubre Python 3.12; para 3.13 hace falta el PPA `deadsnakes`
# (ver README) — y puede hacer falta `python3-dev` para compilar
# cffi/cryptography si no hay wheels manylinux disponibles para la
# arquitectura del build.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

PYTHON_BIN="${PYTHON_BIN:-python3.13}"

if [ ! -d .venv ]; then
    "$PYTHON_BIN" -m venv .venv
fi
source .venv/bin/activate

pip install --upgrade pip -q
pip install --require-hashes -r packaging/requirements.txt
pip install pyinstaller pytest -q
pip install -e . -q

echo "--- Corriendo la suite de tests (incluye el escaneo de 'sin red') ---"
python -m pytest tests/ -q

echo "--- Build con PyInstaller (--onefile) ---"
rm -rf build dist
pyinstaller packaging/keygen.spec --distpath dist --workpath build --noconfirm

echo "--- Generando SHA256SUMS.txt ---"
(
    cd dist
    sha256sum ZNTRPHY > ../packaging/SHA256SUMS.txt
)

echo "Build completo: dist/ZNTRPHY"
echo "Hash en: packaging/SHA256SUMS.txt"
