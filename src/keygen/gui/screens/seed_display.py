import tkinter as tk

from ...core import mnemonic as core_mnemonic
from ..i18n import t
from ..widgets import make_footer, make_primary_button, make_secondary_button, make_subtitle, make_title


class SeedDisplayScreen(tk.Frame):
    """Genera y muestra un mnemonic nuevo. `next_flow` indica a dónde ir
    después de la pantalla de passphrase: "singlesig" o "multisig_cosigner"."""

    def __init__(self, parent, app, next_flow: str):
        super().__init__(parent, bg="#111418")
        self.app = app
        self.next_flow = next_flow
        state = app.state_data

        mnemonic = core_mnemonic.generate_mnemonic(state.word_count, supplement=state.supplement)
        state.mnemonic = mnemonic
        words = mnemonic.split()

        make_title(self, app, t(app, "seed_display.title"))
        make_subtitle(self, app, t(app, "seed_display.subtitle"))

        grid = tk.Frame(self, bg="#111418")
        grid.pack(padx=24, pady=(0, 16))
        cols = 3
        for i, word in enumerate(words):
            row, col = divmod(i, cols)
            cell = tk.Frame(grid, bg="#20242b")
            cell.grid(row=row, column=col, padx=6, pady=6, sticky="ew")
            tk.Label(
                cell, text=f"{i + 1}.", font=app.body_font, bg="#20242b", fg="#8a8f98", width=3,
            ).pack(side="left", padx=(8, 0), pady=6)
            tk.Label(
                cell, text=word, font=app.mono_font, bg="#20242b", fg="#e6e6e6",
            ).pack(side="left", padx=(4, 12), pady=6)

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "seed_display.back_btn"), app.reset_and_go_home).pack(side="left")
        make_primary_button(footer, t(app, "seed_display.continue_btn"), self._continue).pack(side="right")

    def _continue(self):
        from .passphrase import PassphraseScreen

        self.app.show_screen(PassphraseScreen, next_flow=self.next_flow)
