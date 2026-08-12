import tkinter as tk

from ..i18n import t
from ..widgets import make_footer, make_secondary_button, make_subtitle, make_title


class AboutScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#111418")
        self.app = app

        make_title(self, app, t(app, "about.title"))
        make_subtitle(self, app, t(app, "about.text"))

        footer = make_footer(self)
        make_secondary_button(footer, t(app, "about.back_btn"), app.reset_and_go_home).pack(side="left")
