#!/usr/bin/env bash
# Build de ZNTRPHY para macOS. Correr desde la raíz del repo:
#   bash packaging/build_macos.sh
#
# Requiere Python 3.12 o 3.13 (no 3.14+ todavía: coincurve, dependencia
# de bip_utils usada solo para tests, no publica wheel ahí al momento
# de escribir esto — revisar de nuevo cuando lo haga).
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

echo "--- Build con PyInstaller (onedir + .app bundle) ---"
rm -rf build dist
pyinstaller packaging/keygen.spec --distpath dist --workpath build --noconfirm

echo "--- Comprimiendo el .app para distribución ---"
(
    cd dist
    ditto -c -k --sequesterRsrc --keepParent ZNTRPHY.app ZNTRPHY-macos.zip
)

echo "--- Generando SHA256SUMS.txt (del artefacto distribuible, el .zip) ---"
(
    cd dist
    shasum -a 256 ZNTRPHY-macos.zip > ../packaging/SHA256SUMS.txt
)

echo "Build completo: dist/ZNTRPHY.app (y dist/ZNTRPHY-macos.zip para distribuir)"
echo "Hash en: packaging/SHA256SUMS.txt"
