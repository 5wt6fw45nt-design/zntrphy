import tkinter as tk

from ..i18n import t
from ..widgets import make_footer, make_primary_button, make_secondary_button, make_subtitle, make_title, make_warning_box


class MultisigModeScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#111418")
        self.app = app

        make_title(self, app, t(app, "multisig_mode.title"))
        make_subtitle(self, app, t(app, "multisig_mode.subtitle"))

        body = tk.Frame(self, bg="#111418")
        body.pack(fill="both", expand=True, padx=24)

        coord = tk.Frame(body, bg="#20242b")
        coord.pack(fill="x", pady=(0, 12))
        tk.Label(
            coord, text=t(app, "multisig_mode.coord_title"), font=app.subheader_font,
            bg="#20242b", fg="#e6e6e6", anchor="w",
        ).pack(fill="x", padx=14, pady=(10, 2))
        tk.Label(
            coord,
            text=t(app, "multisig_mode.coord_body"),
            font=app.body_font, bg="#20242b", fg="#8a8f98", anchor="w", justify="left", wraplength=720,
        ).pack(fill="x", padx=14, pady=(0, 10))
        make_primary_button(coord, t(app, "multisig_mode.coord_btn"), self._go_coordinator).pack(
            anchor="w", padx=14, pady=(0, 12)
        )

        conv = tk.Frame(body, bg="#20242b")
        conv.pack(fill="x", pady=(0, 12))
        tk.Label(
            conv, text=t(app, "multisig_mode.conv_title"), font=app.subheader_font,
            bg="#20242b", fg="#e6e6e6", anchor="w",
        ).pack(fill="x", padx=14, pady=(10, 2))
        tk.Label(
            conv,
            text=t(app, "multisig_mode.conv_body"),
            font=app.body_font, bg="#20242b", fg="#8a8f98", anchor="w", justify="left", wraplength=720,
        ).pack(fill="x", padx=14, pady=(0, 6))
        make_warning_box(conv, app, t(app, "multisig_mode.conv_warning"))
        make_primary_button(conv, t(app, "multisig_mode.conv_btn"), self._go_convenience).pack(
            anchor="w", padx=14, pady=(0, 12)
        )

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "multisig_mode.back_btn"), app.reset_and_go_home).pack(side="left")

    def _go_coordinator(self):
        self.app.state_data.multisig_mode = "coordinador"
        from .entropy_collect import EntropyScreen

        self.app.show_screen(EntropyScreen, next_flow="multisig_cosigner")

    def _go_convenience(self):
        self.app.state_data.multisig_mode = "conveniencia"
        from .multisig_convenience import MultisigConvenienceScreen

        self.app.show_screen(MultisigConvenienceScreen)
