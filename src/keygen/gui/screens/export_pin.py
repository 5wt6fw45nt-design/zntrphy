import json
import tkinter as tk
from tkinter import filedialog, messagebox

from ...crypto_at_rest import cipher as core_cipher
from ...crypto_at_rest import pin as core_pin
from ..i18n import t
from ..widgets import (
    make_footer,
    make_primary_button,
    make_secondary_button,
    make_subtitle,
    make_title,
    make_warning_box,
)


def _build_export_payload(state, kind: str) -> dict:
    if kind == "singlesig":
        result = state.singlesig_result
        return {
            "tipo": "singlesig",
            "mnemonic": state.mnemonic,
            "passphrase": state.passphrase,
            "fingerprint": result.fingerprint,
            "account_xpub": result.account_xpub,
            "receive": result.receive,
            "change": result.change,
        }

    result = state.multisig_result
    payload = {
        "tipo": "multisig",
        "m": result.m,
        "n": result.n,
        "receive": result.receive,
        "change": result.change,
    }
    if state.convenience_result is not None:
        payload["semillas"] = state.convenience_result.mnemonics
    else:
        payload["mi_semilla"] = state.mnemonic
        payload["mi_passphrase"] = state.passphrase
    return payload


class ExportPinScreen(tk.Frame):
    """Cifra (Argon2id + AES-256-GCM, ver `keygen.crypto_at_rest`) los datos
    de la pantalla de resumen y los guarda en un archivo, solo cuando el
    usuario lo pide explícitamente acá. Nada se escribe a disco antes de
    este paso."""

    def __init__(self, parent, app, kind: str):
        super().__init__(parent, bg="#111418")
        self.app = app
        self.kind = kind

        make_title(self, app, t(app, "export.title"))
        make_subtitle(self, app, t(app, "export.subtitle"))
        make_warning_box(self, app, t(app, "export.warning"))

        body = tk.Frame(self, bg="#111418")
        body.pack(fill="x", padx=24)

        tk.Label(body, text=t(app, "export.pin_label"), font=app.body_font, bg="#111418", fg="#e6e6e6", anchor="w").pack(fill="x")
        self.entry1 = tk.Entry(
            body, font=app.mono_font, bg="#20242b", fg="#e6e6e6", insertbackground="#e6e6e6", show="•",
        )
        self.entry1.pack(fill="x", ipady=6, pady=(2, 8))

        tk.Label(body, text=t(app, "export.confirm_label"), font=app.body_font, bg="#111418", fg="#e6e6e6", anchor="w").pack(fill="x")
        self.entry2 = tk.Entry(
            body, font=app.mono_font, bg="#20242b", fg="#e6e6e6", insertbackground="#e6e6e6", show="•",
        )
        self.entry2.pack(fill="x", ipady=6, pady=(2, 8))

        self.status_label = tk.Label(
            body, text="", font=app.body_font, bg="#111418", fg="#8a8f98", anchor="w", justify="left", wraplength=700,
        )
        self.status_label.pack(fill="x", pady=(4, 0))

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "export.back_btn"), app.reset_and_go_home).pack(side="left")
        make_primary_button(footer, t(app, "export.export_btn"), self._export).pack(side="right")

    def _export(self):
        pin1, pin2 = self.entry1.get(), self.entry2.get()
        if pin1 != pin2:
            messagebox.showerror(t(self.app, "common.error"), t(self.app, "export.error_mismatch"))
            return
        try:
            core_pin.validate_length(pin1)
        except ValueError:
            messagebox.showerror(
                t(self.app, "common.error"),
                t(self.app, "export.error_pin_too_short", min_length=core_pin.MIN_LENGTH),
            )
            return

        path = filedialog.asksaveasfilename(
            title=t(self.app, "export.dialog_title"),
            defaultextension=".zntrphy.json",
            filetypes=[(t(self.app, "export.file_type_label"), "*.zntrphy.json")],
        )
        if not path:
            return

        payload = _build_export_payload(self.app.state_data, self.kind)
        plaintext = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        envelope = core_cipher.encrypt(plaintext, pin1)
        warning = t(self.app, "export.warning_weak_pin") if core_pin.is_weak(pin1) else None

        # Higiene: ya no necesitamos el PIN en texto plano ni en los widgets.
        pin1 = pin2 = ""
        self.entry1.delete(0, "end")
        self.entry2.delete(0, "end")

        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(envelope, f, indent=2)
        except OSError as e:
            messagebox.showerror(
                t(self.app, "export.error_save_title"),
                t(self.app, "export.error_save_body", path=path, error=e),
            )
            return

        msg = t(self.app, "export.success_saved", path=path)
        if warning:
            msg += t(self.app, "export.success_warning_suffix", warning=warning)
        self.status_label.configure(text=msg)
        messagebox.showinfo(t(self.app, "export.success_title"), msg)
