import tkinter as tk

from ..i18n import t
from ..widgets import make_footer, make_primary_button, make_secondary_button, make_subtitle, make_title


class WelcomeScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#111418")
        self.app = app

        make_title(self, app, t(app, "welcome.title"))
        make_subtitle(self, app, t(app, "welcome.subtitle"))

        body = tk.Frame(self, bg="#111418")
        body.pack(fill="both", expand=True, padx=24)

        tk.Label(
            body, text=t(app, "welcome.what_to_generate"), font=app.subheader_font,
            bg="#111418", fg="#e6e6e6", anchor="w",
        ).pack(fill="x", pady=(8, 12))

        make_primary_button(
            body, t(app, "welcome.singlesig_btn"), self._go_singlesig
        ).pack(fill="x", pady=6, ipady=6)
        make_primary_button(
            body, t(app, "welcome.multisig_btn"), self._go_multisig
        ).pack(fill="x", pady=6, ipady=6)
        make_secondary_button(
            body, t(app, "welcome.last_word_btn"), self._go_last_word
        ).pack(fill="x", pady=(14, 6), ipady=6)

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "welcome.about_btn"), self._go_about).pack(side="left")
        make_secondary_button(footer, t(app, "welcome.lang_toggle"), app.toggle_language).pack(
            side="left", padx=(8, 0)
        )
        make_secondary_button(footer, t(app, "welcome.exit_btn"), app.destroy).pack(side="right")

    def _go_singlesig(self):
        self.app.state_data.reset()
        self.app.state_data.flow = "singlesig"
        from .entropy_collect import EntropyScreen

        self.app.show_screen(EntropyScreen, next_flow="singlesig")

    def _go_multisig(self):
        self.app.state_data.reset()
        self.app.state_data.flow = "multisig"
        from .multisig_mode import MultisigModeScreen

        self.app.show_screen(MultisigModeScreen)

    def _go_about(self):
        from .about import AboutScreen

        self.app.show_screen(AboutScreen)

    def _go_last_word(self):
        self.app.state_data.reset()
        from .last_word import LastWordScreen

        self.app.show_screen(LastWordScreen)
