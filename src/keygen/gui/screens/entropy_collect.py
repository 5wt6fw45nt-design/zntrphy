"""Pantalla de recolección de entropía suplementaria (dados + jitter de mouse).

Ambas fuentes son opcionales y se combinan (XOR) con la entropía del CSPRNG
del sistema — ver `keygen.core.entropy`. Nunca reemplazan al CSPRNG, solo
pueden sumar seguridad para quien desconfíe de la fuente de aleatoriedad del
sistema operativo."""
from __future__ import annotations

import time
import tkinter as tk

from ...core import entropy as core_entropy
from ...core import mnemonic as core_mnemonic
from ..i18n import t
from ..widgets import (
    make_footer,
    make_primary_button,
    make_secondary_button,
    make_subtitle,
    make_title,
)

WORD_COUNTS = sorted(core_mnemonic.WORD_COUNT_TO_ENTROPY_BYTES)


class EntropyScreen(tk.Frame):
    def __init__(self, parent, app, next_flow: str):
        super().__init__(parent, bg="#111418")
        self.app = app
        self.next_flow = next_flow
        self._mouse_events: list[tuple[float, float, float]] = []
        self._t0 = time.monotonic()

        make_title(self, app, t(app, "entropy.title"))
        make_subtitle(self, app, t(app, "entropy.subtitle"))

        body = tk.Frame(self, bg="#111418")
        body.pack(fill="both", expand=True, padx=24)

        # Selector de cantidad de palabras
        wc_frame = tk.Frame(body, bg="#111418")
        wc_frame.pack(fill="x", pady=(0, 16))
        tk.Label(
            wc_frame, text=t(app, "entropy.word_count_label"),
            font=app.body_font, bg="#111418", fg="#e6e6e6",
        ).pack(side="left")
        self.word_count_var = tk.IntVar(value=self.app.state_data.word_count or 24)
        for wc in WORD_COUNTS:
            tk.Radiobutton(
                wc_frame, text=str(wc), variable=self.word_count_var, value=wc,
                bg="#111418", fg="#e6e6e6", selectcolor="#20242b",
                activebackground="#111418", activeforeground="#e6e6e6",
            ).pack(side="left", padx=6)

        # Dados
        tk.Label(
            body, text=t(app, "entropy.dice_label"),
            font=app.body_font, bg="#111418", fg="#e6e6e6", anchor="w",
        ).pack(fill="x", pady=(8, 4))
        self.dice_var = tk.StringVar()
        self.dice_entry = tk.Entry(
            body, textvariable=self.dice_var, font=app.mono_font, bg="#20242b", fg="#e6e6e6",
            insertbackground="#e6e6e6",
        )
        self.dice_entry.pack(fill="x", ipady=6)
        # trace_add (no <KeyRelease>) para que el contador se actualice sin
        # importar cómo cambie el valor: tecleado, pegado (Cmd+V), o
        # dictado/entrada por accesibilidad.
        self.dice_var.trace_add("write", self._update_dice_bits)

        self.dice_bits_label = tk.Label(
            body, text=t(app, "entropy.dice_bits_label", bits=0.0), font=app.body_font,
            bg="#111418", fg="#8a8f98", anchor="w",
        )
        self.dice_bits_label.pack(fill="x", pady=(4, 16))

        # Mouse jitter
        tk.Label(
            body, text=t(app, "entropy.mouse_label"),
            font=app.body_font, bg="#111418", fg="#e6e6e6", anchor="w",
        ).pack(fill="x")
        self.canvas = tk.Canvas(body, height=120, bg="#20242b", highlightthickness=0, cursor="crosshair")
        self.canvas.pack(fill="x", pady=(4, 4))
        self.canvas.bind("<Motion>", self._on_mouse_motion)

        self.mouse_count_label = tk.Label(
            body, text=t(app, "entropy.mouse_count_label", count=0), font=app.body_font,
            bg="#111418", fg="#8a8f98", anchor="w",
        )
        self.mouse_count_label.pack(fill="x", pady=(4, 16))

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "entropy.back_btn"), app.reset_and_go_home).pack(side="left")
        make_primary_button(footer, t(app, "entropy.continue_btn"), self._continue).pack(side="right")

    def _update_dice_bits(self, *_trace_args):
        bits = core_entropy.dice_entropy_bits(self.dice_var.get())
        self.dice_bits_label.configure(text=t(self.app, "entropy.dice_bits_label", bits=bits))

    def _on_mouse_motion(self, event):
        now = time.monotonic() - self._t0
        self._mouse_events.append((event.x, event.y, now))
        self.mouse_count_label.configure(
            text=t(self.app, "entropy.mouse_count_label", count=len(self._mouse_events))
        )

    def _build_supplement(self) -> bytes | None:
        parts = []
        dice_bytes = core_entropy.dice_rolls_to_bytes(self.dice_var.get())
        if dice_bytes:
            parts.append(dice_bytes)
        mouse_bytes = core_entropy.mouse_events_to_bytes(self._mouse_events)
        if mouse_bytes:
            parts.append(mouse_bytes)
        if not parts:
            return None
        return b"".join(parts)

    def _continue(self):
        state = self.app.state_data
        state.word_count = self.word_count_var.get()
        state.supplement = self._build_supplement()

        from .seed_display import SeedDisplayScreen

        self.app.show_screen(SeedDisplayScreen, next_flow=self.next_flow)
