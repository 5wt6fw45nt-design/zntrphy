import tkinter as tk
from tkinter import messagebox

from ..i18n import t
from ..widgets import (
    make_footer,
    make_primary_button,
    make_secondary_button,
    make_subtitle,
    make_title,
    make_warning_box,
)


class PassphraseScreen(tk.Frame):
    def __init__(self, parent, app, next_flow: str):
        super().__init__(parent, bg="#111418")
        self.app = app
        self.next_flow = next_flow

        make_title(self, app, t(app, "passphrase.title"))
        make_subtitle(self, app, t(app, "passphrase.subtitle"))
        make_warning_box(self, app, t(app, "passphrase.warning"))

        body = tk.Frame(self, bg="#111418")
        body.pack(fill="x", padx=24)

        self.use_passphrase = tk.BooleanVar(value=False)
        tk.Checkbutton(
            body, text=t(app, "passphrase.checkbox"), variable=self.use_passphrase,
            command=self._toggle, bg="#111418", fg="#e6e6e6", selectcolor="#20242b",
            activebackground="#111418", activeforeground="#e6e6e6", font=app.body_font,
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(body, text=t(app, "passphrase.label1"), font=app.body_font, bg="#111418", fg="#e6e6e6", anchor="w").pack(fill="x")
        self.entry1 = tk.Entry(body, font=app.mono_font, bg="#20242b", fg="#e6e6e6", insertbackground="#e6e6e6", show="•", state="disabled")
        self.entry1.pack(fill="x", ipady=6, pady=(2, 8))

        tk.Label(body, text=t(app, "passphrase.label2"), font=app.body_font, bg="#111418", fg="#e6e6e6", anchor="w").pack(fill="x")
        self.entry2 = tk.Entry(body, font=app.mono_font, bg="#20242b", fg="#e6e6e6", insertbackground="#e6e6e6", show="•", state="disabled")
        self.entry2.pack(fill="x", ipady=6, pady=(2, 8))

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "passphrase.back_btn"), app.reset_and_go_home).pack(side="left")
        make_primary_button(footer, t(app, "passphrase.continue_btn"), self._continue).pack(side="right")

    def _toggle(self):
        state = "normal" if self.use_passphrase.get() else "disabled"
        self.entry1.configure(state=state)
        self.entry2.configure(state=state)

    def _continue(self):
        passphrase = ""
        if self.use_passphrase.get():
            p1, p2 = self.entry1.get(), self.entry2.get()
            if p1 != p2:
                messagebox.showerror(t(self.app, "common.error"), t(self.app, "passphrase.error_mismatch"))
                return
            if not p1:
                messagebox.showerror(t(self.app, "common.error"), t(self.app, "passphrase.error_empty"))
                return
            passphrase = p1

        self.app.state_data.passphrase = passphrase
        self.entry1.delete(0, "end")
        self.entry2.delete(0, "end")

        if self.next_flow == "singlesig":
            from .singlesig_summary import SinglesigSummaryScreen

            self.app.show_screen(SinglesigSummaryScreen)
        elif self.next_flow == "multisig_cosigner":
            from .multisig_cosigner_result import MultisigCosignerResultScreen

            self.app.show_screen(MultisigCosignerResultScreen)
