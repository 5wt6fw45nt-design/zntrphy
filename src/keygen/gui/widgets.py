"""Widgets y helpers de estilo compartidos entre pantallas."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk


def make_title(parent, app, text: str) -> tk.Label:
    lbl = tk.Label(parent, text=text, font=app.header_font, bg=_bg(parent), fg="#e6e6e6", anchor="w")
    lbl.pack(fill="x", padx=24, pady=(24, 8))
    return lbl


def make_subtitle(parent, app, text: str) -> tk.Label:
    lbl = tk.Label(
        parent, text=text, font=app.body_font, bg=_bg(parent), fg="#8a8f98",
        anchor="w", justify="left", wraplength=740,
    )
    lbl.pack(fill="x", padx=24, pady=(0, 16))
    return lbl


def make_warning_box(parent, app, text: str, kind: str = "warn") -> tk.Label:
    color = "#f5a623" if kind == "warn" else "#f5423f"
    box = tk.Frame(parent, bg="#20242b", highlightbackground=color, highlightthickness=1)
    box.pack(fill="x", padx=24, pady=(0, 16))
    lbl = tk.Label(
        box, text=text, font=app.warn_font, bg="#20242b", fg=color,
        anchor="w", justify="left", wraplength=720,
    )
    lbl.pack(fill="x", padx=14, pady=10)
    return box


def _make_button(parent, text: str, command, *, bg: str, fg: str, hover_bg: str, font) -> tk.Label:
    # macOS/Aqua ignora bg/fg en tk.Button (renderiza el botón nativo con
    # texto casi invisible sobre fondo oscuro) — un Label clickeable respeta
    # los colores en las tres plataformas objetivo (macOS/Windows/Linux).
    btn = tk.Label(parent, text=text, font=font, bg=bg, fg=fg, padx=18, pady=8, cursor="hand2")

    def _on_click(_event):
        if str(btn.cget("state")) != "disabled":
            command()

    btn.bind("<Button-1>", _on_click)
    btn.bind("<Enter>", lambda _e: btn.configure(bg=hover_bg))
    btn.bind("<Leave>", lambda _e: btn.configure(bg=bg))
    return btn


def make_primary_button(parent, text: str, command) -> tk.Label:
    return _make_button(
        parent, text, command,
        bg="#3fa9f5", fg="#0a0a0a", hover_bg="#63bdf8", font=("Helvetica", 12, "bold"),
    )


def make_secondary_button(parent, text: str, command) -> tk.Label:
    return _make_button(
        parent, text, command,
        bg="#20242b", fg="#e6e6e6", hover_bg="#2a2f38", font=("Helvetica", 11),
    )


def make_footer(parent) -> tk.Frame:
    footer = tk.Frame(parent, bg=_bg(parent))
    footer.pack(fill="x", side="bottom", padx=24, pady=20)
    return footer


def make_scrollable_body(parent, height: int | None = None) -> tk.Frame:
    """Frame con scroll vertical para pantallas con mucho contenido.

    `height`: si se especifica, el área scrolleable queda acotada a esa
    altura en vez de expandirse a ocupar todo el espacio disponible — usar
    cuando la pantalla tiene otros controles (inputs, botones) debajo que
    necesitan espacio garantizado y no deben quedar empujados fuera de la
    ventana visible."""
    outer = tk.Frame(parent, bg=_bg(parent))
    expand = height is None
    outer.pack(fill="both", expand=expand, padx=24)
    if height is not None:
        outer.pack_propagate(False)
        outer.configure(height=height)
    canvas = tk.Canvas(outer, bg=_bg(parent), highlightthickness=0)
    scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas, bg=_bg(parent))
    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    def _on_mousewheel(event):
        # macOS/Windows entregan <MouseWheel> con event.delta; Linux/X11 usa
        # <Button-4>/<Button-5> en su lugar. Sin este bind, el canvas solo se
        # podía desplazar arrastrando la barra a mano, no con la rueda/trackpad.
        if event.num == 4:
            canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            canvas.yview_scroll(1, "units")
        else:
            delta = event.delta if abs(event.delta) < 100 else event.delta // 120
            canvas.yview_scroll(int(-delta), "units")

    # bind_all solo mientras el mouse está sobre el área con scroll: un bind
    # directo en `inner`/`canvas` no dispara cuando el cursor está sobre un
    # widget hijo (Entry, Label, etc.) dentro del área scrolleable.
    def _bind_wheel(_event):
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>", _on_mousewheel)
        canvas.bind_all("<Button-5>", _on_mousewheel)

    def _unbind_wheel(_event):
        canvas.unbind_all("<MouseWheel>")
        canvas.unbind_all("<Button-4>")
        canvas.unbind_all("<Button-5>")

    canvas.bind("<Enter>", _bind_wheel)
    canvas.bind("<Leave>", _unbind_wheel)

    return inner


def _bg(widget) -> str:
    try:
        return widget.cget("bg")
    except tk.TclError:
        return "#111418"


def copy_to_clipboard(widget: tk.Widget, text: str) -> None:
    """Copia `text` al portapapeles con auto-limpieza (ver
    `keygen.util.clipboard_guard`). Solo debe usarse con datos públicos
    (xpub, descriptors, direcciones) — nunca con mnemonic/passphrase/xprv."""
    from ..util.clipboard_guard import copy_with_autoclear

    copy_with_autoclear(widget, text)
