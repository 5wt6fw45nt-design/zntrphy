import json
import tkinter as tk
from tkinter import messagebox

from ...core import multisig as core_multisig
from ..i18n import t
from ..widgets import (
    make_footer,
    make_primary_button,
    make_scrollable_body,
    make_secondary_button,
    make_subtitle,
    make_title,
)


class MultisigAssembleScreen(tk.Frame):
    """Pantalla coordinadora: junta la info pública de N cosigners (algunos ya
    en `state.cosigners`, otros pegados acá como JSON) y arma el descriptor."""

    def __init__(self, parent, app):
        super().__init__(parent, bg="#111418")
        self.app = app
        state = app.state_data

        make_title(self, app, t(app, "assemble.title"))
        make_subtitle(self, app, t(app, "assemble.subtitle"))

        self.body = make_scrollable_body(self, height=180)
        self._render_cosigner_list()

        add_frame = tk.Frame(self, bg="#111418")
        add_frame.pack(fill="x", padx=24, pady=(8, 8))
        tk.Label(
            add_frame, text=t(app, "assemble.paste_label"), font=app.body_font,
            bg="#111418", fg="#e6e6e6", anchor="w",
        ).pack(fill="x")
        self.paste_text = tk.Text(add_frame, font=app.mono_font, bg="#20242b", fg="#e6e6e6", height=4)
        self.paste_text.pack(fill="x", pady=(4, 4))
        make_secondary_button(add_frame, t(app, "assemble.add_btn"), self._add_cosigner).pack(anchor="w")

        m_frame = tk.Frame(self, bg="#111418")
        m_frame.pack(fill="x", padx=24, pady=(8, 8))
        tk.Label(
            m_frame, text=t(app, "assemble.m_label"), font=app.body_font,
            bg="#111418", fg="#e6e6e6",
        ).pack(side="left")
        self.m_var = tk.IntVar(value=state.m)
        self.m_spinbox = tk.Spinbox(
            m_frame, from_=1, to=max(1, len(state.cosigners)), textvariable=self.m_var, width=4,
            font=app.mono_font, bg="#20242b", fg="#e6e6e6",
        )
        self.m_spinbox.pack(side="left", padx=8)

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "assemble.back_btn"), app.reset_and_go_home).pack(side="left")
        make_primary_button(footer, t(app, "assemble.assemble_btn"), self._assemble).pack(side="right")

    def _render_cosigner_list(self):
        for child in list(self.body.winfo_children()):
            child.destroy()
        state = self.app.state_data
        tk.Label(
            self.body, text=t(self.app, "assemble.cosigners_added", n=len(state.cosigners)),
            font=self.app.subheader_font, bg="#111418", fg="#e6e6e6", anchor="w",
        ).pack(fill="x", pady=(0, 8))
        for i, c in enumerate(state.cosigners, start=1):
            tk.Label(
                self.body,
                text=f"{i}. [{c.fingerprint}/{c.derivation_path[2:]}] {c.account_xpub[:24]}…",
                font=self.app.mono_font, bg="#111418", fg="#8a8f98", anchor="w",
            ).pack(fill="x")

    def _add_cosigner(self):
        raw = self.paste_text.get("1.0", "end").strip()
        if not raw:
            return
        try:
            data = json.loads(raw)
            info = core_multisig.CosignerInfo(**data)
        except (json.JSONDecodeError, TypeError) as e:
            messagebox.showerror(
                t(self.app, "common.error"), t(self.app, "assemble.error_invalid_json", error=e)
            )
            return

        self.app.state_data.cosigners.append(info)
        self.paste_text.delete("1.0", "end")
        self._render_cosigner_list()
        self.m_spinbox.configure(to=max(1, len(self.app.state_data.cosigners)))

    def _assemble(self):
        state = self.app.state_data
        m = self.m_var.get()
        try:
            result = core_multisig.assemble_multisig(m, state.cosigners)
        except ValueError as e:
            messagebox.showerror(t(self.app, "common.error"), str(e))
            return

        state.m = m
        state.multisig_result = result

        from .multisig_summary import MultisigSummaryScreen

        self.app.show_screen(MultisigSummaryScreen)
