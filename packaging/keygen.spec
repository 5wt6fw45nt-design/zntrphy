# -*- mode: python ; coding: utf-8 -*-
"""Spec de PyInstaller para ZNTRPHY.

Build (desde la raíz del repo, con el venv activado):
    pyinstaller packaging/keygen.spec --distpath dist --workpath build --noconfirm

Modo de empaquetado según SO:
- macOS: onedir + `.app` bundle (BUNDLE). PyInstaller advierte que
  combinar --onefile con un .app bundle "no tiene sentido" (un .app es un
  directorio, no puede ser un solo archivo) y será un ERROR a partir de la
  v7 — onedir+BUNDLE es la forma soportada de producir un .app real (con
  nombre, ícono e Info.plist propios) en macOS.
- Windows/Linux: --onefile (un solo ejecutable), que es la convención
  estándar en esas plataformas y no tiene el mismo conflicto.

Incluye la wordlist BIP39 vendorizada como dato adicional (la única
dependencia de datos que el código en runtime realmente necesita — los
vectores de test en core/vectors/ NO se empaquetan porque solo los usa la
suite de tests, nunca la app corriendo)."""
import sys
from pathlib import Path

SPEC_DIR = Path(SPECPATH)
REPO_ROOT = SPEC_DIR.parent
SRC_DIR = REPO_ROOT / "src"
BRANDING_DIR = REPO_ROOT / "branding"

block_cipher = None
IS_MACOS = sys.platform == "darwin"

datas = [
    (str(SRC_DIR / "keygen" / "core" / "wordlists" / "english.txt"), "keygen/core/wordlists"),
    (str(SRC_DIR / "keygen" / "gui" / "assets" / "icon.png"), "keygen/gui/assets"),
]

a = Analysis(
    [str(SPEC_DIR / "entry_point.py")],
    pathex=[str(SRC_DIR)],
    binaries=[],
    datas=datas,
    hiddenimports=[
        "embit",
        "embit.bip39",
        "embit.bip32",
        "embit.networks",
        "embit.descriptor",
        "embit.descriptor.descriptor",
        "embit.descriptor.checksum",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    cipher=block_cipher,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

if IS_MACOS:
    # onedir: el EXE no incluye los binarios (exclude_binaries=True), y
    # COLLECT arma el directorio con todo junto, que BUNDLE empaqueta como
    # ZNTRPHY.app/Contents/MacOS/...
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name="ZNTRPHY",
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=True,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        upx_exclude=[],
        name="ZNTRPHY",
    )
    app = BUNDLE(
        coll,
        name="ZNTRPHY.app",
        icon=str(BRANDING_DIR / "ZNTRPHY.icns"),
        bundle_identifier="com.fnalysis.zntrphy",
        info_plist={
            "CFBundleName": "ZNTRPHY",
            "CFBundleDisplayName": "ZNTRPHY",
            "NSHighResolutionCapable": True,
            "NSHumanReadableCopyright": "© fnalysis.com",
        },
    )
else:
    # Windows/Linux: --onefile clásico, un solo binario autocontenido.
    # El ícono .ico solo lo usa el bootloader de Windows (Linux lo ignora).
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name="ZNTRPHY",
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=str(BRANDING_DIR / "ZNTRPHY.ico"),
    )
