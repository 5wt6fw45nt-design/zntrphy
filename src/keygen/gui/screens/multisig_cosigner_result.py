import dataclasses
import json
import tkinter as tk

from ...core import multisig as core_multisig
from ...core import seed as core_seed
from ..i18n import t
from ..widgets import (
    copy_to_clipboard,
    make_footer,
    make_primary_button,
    make_secondary_button,
    make_subtitle,
    make_title,
)


class MultisigCosignerResultScreen(tk.Frame):
    """Muestra la info PÚBLICA (fingerprint + xpub + ruta) del cosigner recién
    generado. Esto es lo único que hace falta compartir con quien arme el
    multisig — nunca la semilla."""

    def __init__(self, parent, app):
        super().__init__(parent, bg="#111418")
        self.app = app
        state = app.state_data

        root = core_seed.root_key_from_mnemonic(state.mnemonic, passphrase=state.passphrase)
        info = core_multisig.generate_cosigner_info(root, script_type=state.script_type)
        state.cosigners.append(info)

        make_title(self, app, t(app, "cosigner_result.title"))
        make_subtitle(self, app, t(app, "cosigner_result.subtitle"))

        fragment_json = json.dumps(dataclasses.asdict(info), indent=2, ensure_ascii=False)

        text = tk.Text(self, font=app.mono_font, bg="#20242b", fg="#e6e6e6", height=10, wrap="word")
        text.insert("1.0", fragment_json)
        text.configure(state="disabled")
        text.pack(fill="both", expand=True, padx=24, pady=(0, 12))

        make_secondary_button(
            self, t(app, "cosigner_result.copy_btn"), lambda: copy_to_clipboard(self, fragment_json)
        ).pack(anchor="w", padx=24, pady=(0, 12))

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "cosigner_result.back_btn"), app.reset_and_go_home).pack(side="left")
        make_primary_button(footer, t(app, "cosigner_result.assemble_btn"), self._go_assemble).pack(side="right")

    def _go_assemble(self):
        from .multisig_assemble import MultisigAssembleScreen

        self.app.show_screen(MultisigAssembleScreen)
