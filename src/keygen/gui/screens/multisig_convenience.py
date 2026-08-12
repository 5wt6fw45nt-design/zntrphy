import tkinter as tk
from tkinter import messagebox

from ...core import mnemonic as core_mnemonic
from ...core import multisig as core_multisig
from ..i18n import t
from ..widgets import make_footer, make_primary_button, make_secondary_button, make_subtitle, make_title, make_warning_box

WORD_COUNTS = sorted(core_mnemonic.WORD_COUNT_TO_ENTROPY_BYTES)


class MultisigConvenienceScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#111418")
        self.app = app
        state = app.state_data

        make_title(self, app, t(app, "convenience.title"))
        make_warning_box(self, app, t(app, "convenience.warning"))

        body = tk.Frame(self, bg="#111418")
        body.pack(fill="x", padx=24)

        row1 = tk.Frame(body, bg="#111418")
        row1.pack(fill="x", pady=(0, 10))
        tk.Label(row1, text=t(app, "convenience.n_label"), font=app.body_font, bg="#111418", fg="#e6e6e6").pack(side="left")
        self.n_var = tk.IntVar(value=state.n or 3)
        tk.Spinbox(row1, from_=2, to=15, textvariable=self.n_var, width=4, font=app.mono_font,
                   bg="#20242b", fg="#e6e6e6").pack(side="left", padx=8)

        tk.Label(row1, text=t(app, "convenience.m_label"), font=app.body_font, bg="#111418", fg="#e6e6e6").pack(
            side="left", padx=(24, 0)
        )
        self.m_var = tk.IntVar(value=state.m or 2)
        tk.Spinbox(row1, from_=1, to=15, textvariable=self.m_var, width=4, font=app.mono_font,
                   bg="#20242b", fg="#e6e6e6").pack(side="left", padx=8)

        row2 = tk.Frame(body, bg="#111418")
        row2.pack(fill="x", pady=(0, 10))
        tk.Label(row2, text=t(app, "convenience.words_label"), font=app.body_font, bg="#111418", fg="#e6e6e6").pack(side="left")
        self.word_count_var = tk.IntVar(value=state.word_count or 24)
        for wc in WORD_COUNTS:
            tk.Radiobutton(
                row2, text=str(wc), variable=self.word_count_var, value=wc,
                bg="#111418", fg="#e6e6e6", selectcolor="#20242b",
                activebackground="#111418", activeforeground="#e6e6e6",
            ).pack(side="left", padx=6)

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "convenience.back_btn"), app.reset_and_go_home).pack(side="left")
        make_primary_button(footer, t(app, "convenience.generate_btn"), self._generate).pack(side="right")

    def _generate(self):
        m, n = self.m_var.get(), self.n_var.get()
        if not (1 <= m <= n):
            messagebox.showerror(t(self.app, "common.error"), t(self.app, "convenience.error_mn"))
            return

        state = self.app.state_data
        state.m, state.n = m, n
        state.word_count = self.word_count_var.get()
        state.convenience_result = core_multisig.generate_convenience_multisig(
            m=m, n=n, word_count=state.word_count, script_type=state.script_type
        )
        state.multisig_result = state.convenience_result.descriptors

        from .multisig_convenience_seeds import MultisigConvenienceSeedsScreen

        self.app.show_screen(MultisigConvenienceSeedsScreen)
