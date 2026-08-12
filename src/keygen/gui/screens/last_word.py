"""Calculadora de la última palabra de un mnemonic BIP39.

Dadas N-1 palabras (11/14/17/20/23) que el usuario ya generó por su cuenta
(dados físicos, otra ejecución de esta misma app, etc.), calcula todas las
palabras finales que completan un checksum BIP39 válido — ver
`keygen.core.mnemonic.compute_last_word_candidates`. No genera entropía
nueva por sí sola: los bits libres de la última palabra los elige el
usuario (a mano, entre las opciones) o el CSPRNG del sistema (botón
"al azar"), nunca esta pantalla por sí misma."""
from __future__ import annotations

import secrets
import tkinter as tk
from tkinter import messagebox

from ...core import mnemonic as core_mnemonic
from ..i18n import t
from ..widgets import (
    make_footer,
    make_primary_button,
    make_scrollable_body,
    make_secondary_button,
    make_subtitle,
    make_title,
    make_warning_box,
)


class LastWordScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#111418")
        self.app = app
        self._known_words: list[str] = []
        self._candidates: list[str] = []

        make_title(self, app, t(app, "last_word.title"))
        make_subtitle(self, app, t(app, "last_word.subtitle"))
        make_warning_box(self, app, t(app, "last_word.warning"))

        input_frame = tk.Frame(self, bg="#111418")
        input_frame.pack(fill="x", padx=24)
        tk.Label(
            input_frame, text=t(app, "last_word.input_label"), font=app.body_font,
            bg="#111418", fg="#e6e6e6", anchor="w",
        ).pack(fill="x")
        self.input_text = tk.Text(
            input_frame, font=app.mono_font, bg="#20242b", fg="#e6e6e6",
            insertbackground="#e6e6e6", height=3,
        )
        self.input_text.pack(fill="x", pady=(4, 8))
        make_secondary_button(
            input_frame, t(app, "last_word.calculate_btn"), self._calculate
        ).pack(anchor="w", pady=(0, 12))

        self.results_container = make_scrollable_body(self, height=240)

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "last_word.back_btn"), app.reset_and_go_home).pack(side="left")

    def _calculate(self):
        raw = self.input_text.get("1.0", "end").strip()
        words = raw.split()
        try:
            candidates = core_mnemonic.compute_last_word_candidates(words)
        except ValueError as e:
            messagebox.showerror(t(self.app, "common.error"), str(e))
            return

        self._known_words = [w.strip().lower() for w in words]
        self._candidates = candidates
        self._render_results()

    def _render_results(self):
        for child in list(self.results_container.winfo_children()):
            child.destroy()

        tk.Label(
            self.results_container,
            text=t(self.app, "last_word.results_title", count=len(self._candidates)),
            font=self.app.subheader_font, bg="#111418", fg="#e6e6e6", anchor="w",
        ).pack(fill="x", pady=(0, 8))

        make_primary_button(
            self.results_container, t(self.app, "last_word.random_btn"), self._pick_random
        ).pack(fill="x", pady=(0, 14), ipady=6)

        tk.Label(
            self.results_container, text=t(self.app, "last_word.pick_manually_label"),
            font=self.app.body_font, bg="#111418", fg="#8a8f98", anchor="w",
        ).pack(fill="x", pady=(0, 6))

        grid = tk.Frame(self.results_container, bg="#111418")
        grid.pack(fill="x")
        cols = 4
        for col in range(cols):
            grid.grid_columnconfigure(col, weight=1)
        for i, word in enumerate(self._candidates):
            row, col = divmod(i, cols)
            cell = tk.Frame(grid, bg="#20242b")
            cell.grid(row=row, column=col, padx=4, pady=4, sticky="ew")
            lbl = tk.Label(
                cell, text=word, font=self.app.mono_font, bg="#20242b", fg="#e6e6e6",
                cursor="hand2", padx=10, pady=8,
            )
            lbl.pack(fill="both", expand=True)
            lbl.bind("<Button-1>", lambda _e, w=word: self._choose(w))
            lbl.bind("<Enter>", lambda _e, w=lbl: w.configure(bg="#2a2f38"))
            lbl.bind("<Leave>", lambda _e, w=lbl: w.configure(bg="#20242b"))

    def _pick_random(self):
        self._choose(secrets.choice(self._candidates))

    def _choose(self, word: str):
        full_words = self._known_words + [word]
        mnemonic = " ".join(full_words)
        state = self.app.state_data
        state.mnemonic = mnemonic
        state.word_count = len(full_words)
        self._show_chosen(mnemonic)

    def _show_chosen(self, mnemonic: str):
        for child in list(self.results_container.winfo_children()):
            child.destroy()

        tk.Label(
            self.results_container, text=t(self.app, "last_word.chosen_title"),
            font=self.app.subheader_font, bg="#111418", fg="#e6e6e6", anchor="w",
        ).pack(fill="x", pady=(0, 4))
        tk.Label(
            self.results_container, text=t(self.app, "last_word.chosen_subtitle"),
            font=self.app.body_font, bg="#111418", fg="#8a8f98", anchor="w",
            justify="left", wraplength=700,
        ).pack(fill="x", pady=(0, 12))

        words = mnemonic.split()
        grid = tk.Frame(self.results_container, bg="#111418")
        grid.pack(fill="x", pady=(0, 14))
        cols = 3
        for i, word in enumerate(words):
            row, col = divmod(i, cols)
            cell = tk.Frame(grid, bg="#20242b")
            cell.grid(row=row, column=col, padx=6, pady=6, sticky="ew")
            fg = "#3fa9f5" if i == len(words) - 1 else "#e6e6e6"
            tk.Label(
                cell, text=f"{i + 1}.", font=self.app.body_font, bg="#20242b", fg="#8a8f98", width=3,
            ).pack(side="left", padx=(8, 0), pady=6)
            tk.Label(
                cell, text=word, font=self.app.mono_font, bg="#20242b", fg=fg,
            ).pack(side="left", padx=(4, 12), pady=6)

        btn_frame = tk.Frame(self.results_container, bg="#111418")
        btn_frame.pack(fill="x")
        make_primary_button(
            btn_frame, t(self.app, "last_word.continue_singlesig_btn"),
            lambda: self._continue("singlesig"),
        ).pack(fill="x", pady=(0, 6), ipady=6)
        make_secondary_button(
            btn_frame, t(self.app, "last_word.continue_multisig_btn"),
            lambda: self._continue("multisig_cosigner"),
        ).pack(fill="x", ipady=6)

    def _continue(self, next_flow: str):
        from .passphrase import PassphraseScreen

        self.app.show_screen(PassphraseScreen, next_flow=next_flow)
