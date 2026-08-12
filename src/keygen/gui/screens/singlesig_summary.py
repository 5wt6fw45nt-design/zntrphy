import tkinter as tk

from ...core import descriptors as core_descriptors
from ...core import seed as core_seed
from ..i18n import t
from ..widgets import (
    copy_to_clipboard,
    make_footer,
    make_primary_button,
    make_scrollable_body,
    make_secondary_button,
    make_subtitle,
    make_title,
)


class SinglesigSummaryScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#111418")
        self.app = app
        state = app.state_data

        root = core_seed.root_key_from_mnemonic(state.mnemonic, passphrase=state.passphrase)
        result = core_descriptors.build_singlesig_descriptors(root)
        state.singlesig_result = result

        make_title(self, app, t(app, "singlesig_summary.title"))
        make_subtitle(self, app, t(app, "singlesig_summary.subtitle"))

        body = make_scrollable_body(self)

        self._row(body, app, t(app, "singlesig_summary.fingerprint_label"), result.fingerprint)
        self._row(body, app, t(app, "singlesig_summary.xpub_label"), result.account_xpub)
        self._row(body, app, t(app, "singlesig_summary.receive_label"), result.receive)
        self._row(body, app, t(app, "singlesig_summary.change_label"), result.change)

        addr0 = core_descriptors.derive_address(result.receive, 0)
        addr1 = core_descriptors.derive_address(result.receive, 1)
        self._row(body, app, t(app, "singlesig_summary.addr0_label"), addr0)
        self._row(body, app, t(app, "singlesig_summary.addr1_label"), addr1)

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "singlesig_summary.back_btn"), app.reset_and_go_home).pack(side="left")
        make_primary_button(footer, t(app, "singlesig_summary.export_btn"), self._export).pack(side="right")

    def _row(self, body, app, label, value):
        frame = tk.Frame(body, bg="#111418")
        frame.pack(fill="x", pady=(0, 12))
        tk.Label(
            frame, text=label, font=app.subheader_font, bg="#111418", fg="#8a8f98", anchor="w",
        ).pack(fill="x")
        value_row = tk.Frame(frame, bg="#20242b")
        value_row.pack(fill="x", pady=(4, 0))
        entry = tk.Entry(value_row, font=app.mono_font, bg="#20242b", fg="#e6e6e6", relief="flat")
        entry.insert(0, value)
        entry.configure(state="readonly", readonlybackground="#20242b")
        entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(8, 4))
        make_secondary_button(value_row, t(app, "common.copy"), lambda: copy_to_clipboard(self, value)).pack(
            side="right", padx=6, pady=4
        )

    def _export(self):
        from .export_pin import ExportPinScreen

        self.app.show_screen(ExportPinScreen, kind="singlesig")
