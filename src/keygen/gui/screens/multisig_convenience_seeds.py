import tkinter as tk

from ..i18n import t
from ..widgets import make_footer, make_primary_button, make_scrollable_body, make_secondary_button, make_title, make_warning_box


class MultisigConvenienceSeedsScreen(tk.Frame):
    """Muestra las N semillas generadas en modo conveniencia, una por una."""

    def __init__(self, parent, app):
        super().__init__(parent, bg="#111418")
        self.app = app
        state = app.state_data
        result = state.convenience_result

        make_title(self, app, t(app, "convenience_seeds.title"))
        make_warning_box(self, app, t(app, "convenience_seeds.warning", n=len(result.mnemonics)))

        body = make_scrollable_body(self)
        for i, mnemonic in enumerate(result.mnemonics, start=1):
            frame = tk.Frame(body, bg="#20242b")
            frame.pack(fill="x", pady=(0, 10))
            tk.Label(
                frame, text=t(app, "convenience_seeds.signer_label", i=i), font=app.subheader_font,
                bg="#20242b", fg="#e6e6e6", anchor="w",
            ).pack(fill="x", padx=12, pady=(8, 2))
            tk.Label(
                frame, text=mnemonic, font=app.mono_font, bg="#20242b", fg="#e6e6e6",
                anchor="w", justify="left", wraplength=740,
            ).pack(fill="x", padx=12, pady=(0, 10))

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "convenience_seeds.back_btn"), app.reset_and_go_home).pack(side="left")
        make_primary_button(footer, t(app, "convenience_seeds.continue_btn"), self._continue).pack(side="right")

    def _continue(self):
        from .multisig_summary import MultisigSummaryScreen

        self.app.show_screen(MultisigSummaryScreen)
