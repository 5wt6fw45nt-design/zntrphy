#!/usr/bin/env bash
# Build de ZNTRPHY para Linux. Correr desde la raíz del repo:
#   bash packaging/build_linux.sh
#
# NOTA: escrito con la misma estructura que build_macos.sh (probado y
# funcionando), pero no se pudo probar en una máquina Linux real durante el
# desarrollo — solo se disponía de macOS. Revisar con cuidado antes de
# confiar en él para un release. En particular: tkinter en Linux suele
# necesitar el paquete del sistema `python3-tk` instalado aparte (no viene
# con pip), y puede hacer falta `python3-dev` para compilar cffi/cryptography
# si no hay wheels manylinux disponibles para la arquitectura del build.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

PYTHON_BIN="${PYTHON_BIN:-python3.12}"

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
