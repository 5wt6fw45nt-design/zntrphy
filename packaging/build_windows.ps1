# Build de ZNTRPHY para Windows. Correr desde la raíz del repo en
# PowerShell:
#   .\packaging\build_windows.ps1
#
# NOTA: este script fue escrito con la misma estructura que build_macos.sh
# (que sí se probó y corrió con éxito), pero no pudo probarse en una máquina
# Windows real durante el desarrollo — solo se disponía de macOS. Revisar
# con cuidado antes de confiar en él para un release, especialmente los
# pasos de venv/activate (que difieren de bash) y el hash del artefacto.
$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}
& .\.venv\Scripts\Activate.ps1

pip install --upgrade pip -q
pip install --require-hashes -r packaging\requirements.txt
pip install pyinstaller pytest -q
pip install -e . -q

Write-Host "--- Corriendo la suite de tests (incluye el escaneo de 'sin red') ---"
python -m pytest tests/ -q

Write-Host "--- Build con PyInstaller (--onefile) ---"
Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue
pyinstaller packaging\keygen.spec --distpath dist --workpath build --noconfirm

Write-Host "--- Generando SHA256SUMS.txt ---"
$hash = Get-FileHash "dist\ZNTRPHY.exe" -Algorithm SHA256
"$($hash.Hash.ToLower())  ZNTRPHY.exe" | Out-File -Encoding ascii packaging\SHA256SUMS.txt

Write-Host "Build completo: dist\ZNTRPHY.exe"
Write-Host "Hash en: packaging\SHA256SUMS.txt"
