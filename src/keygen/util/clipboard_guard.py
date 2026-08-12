"""Copia al portapapeles con auto-limpieza.

El portapapeles del sistema es un vector de exfiltración incluso en una
máquina offline (herramientas de sincronización de portapapeles entre
dispositivos, otras apps que lo leen). Por eso: nunca se copian secretos
reales (mnemonic/passphrase/xprv) al portapapeles en esta app — solo datos
públicos (xpub, descriptors, direcciones) — y aun esos se limpian solos
después de `seconds` segundos, siempre que el usuario no haya copiado otra
cosa encima mientras tanto (se verifica que el contenido actual siga siendo
exactamente el que copiamos antes de borrarlo)."""
from __future__ import annotations

import tkinter as tk

DEFAULT_CLEAR_SECONDS = 90


def _clear_if_unchanged(widget: tk.Misc, expected: str) -> None:
    try:
        current = widget.clipboard_get()
    except tk.TclError:
        return  # portapapeles vacío o con contenido no textual
    if current == expected:
        widget.clipboard_clear()


def copy_with_autoclear(widget: tk.Misc, text: str, seconds: int = DEFAULT_CLEAR_SECONDS) -> None:
    widget.clipboard_clear()
    widget.clipboard_append(text)
    widget.after(seconds * 1000, lambda: _clear_if_unchanged(widget, text))
