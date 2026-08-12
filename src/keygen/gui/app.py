"""Ventana principal y máquina de estados de navegación de la GUI (tkinter).

Cada pantalla es una `tk.Frame` bajo `keygen.gui.screens`. `App.show_screen`
destruye la pantalla actual y monta la siguiente — mantiene el código de cada
pantalla independiente y fácil de revisar/auditar por separado."""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont

from .i18n import DEFAULT_LANGUAGE, t
from .state import SessionState

ASSETS_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / (
    "keygen/gui/assets" if hasattr(sys, "_MEIPASS") else "assets"
)

WINDOW_SIZE = "900x760"

BG = "#111418"
FG = "#e6e6e6"
ACCENT = "#3fa9f5"
WARN = "#f5a623"
DANGER = "#f5423f"
MUTED = "#8a8f98"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.language = DEFAULT_LANGUAGE  # preferencia de app, sobrevive a reset_and_go_home
        self.title(t(self, "app.window_title"))
        self.geometry(WINDOW_SIZE)
        self.minsize(760, 640)
        self.configure(bg=BG)
        self._set_window_icon()

        self.state_data = SessionState()

        self.header_font = tkfont.Font(family="Helvetica", size=20, weight="bold")
        self.subheader_font = tkfont.Font(family="Helvetica", size=13, weight="bold")
        self.body_font = tkfont.Font(family="Helvetica", size=11)
        self.mono_font = tkfont.Font(family="Courier", size=11)
        self.warn_font = tkfont.Font(family="Helvetica", size=11, weight="bold")

        self._container = tk.Frame(self, bg=BG)
        self._container.pack(fill="both", expand=True)
        self._current: tk.Frame | None = None

        from .screens.welcome import WelcomeScreen

        self.show_screen(WelcomeScreen)

    def _set_window_icon(self) -> None:
        icon_path = ASSETS_DIR / "icon.png"
        if not icon_path.exists():
            return
        try:
            self._icon_image = tk.PhotoImage(file=str(icon_path))
            self.iconphoto(True, self._icon_image)
        except tk.TclError:
            pass  # ícono opcional — no debe impedir que la app arranque

    def show_screen(self, screen_cls, **kwargs) -> None:
        if self._current is not None:
            self._current.destroy()
        self._current = screen_cls(self._container, self, **kwargs)
        self._current.pack(fill="both", expand=True)

    def reset_and_go_home(self) -> None:
        self.state_data.reset()
        from .screens.welcome import WelcomeScreen

        self.show_screen(WelcomeScreen)

    def toggle_language(self) -> None:
        self.language = "en" if self.language == "es" else "es"
        self.title(t(self, "app.window_title"))
        self.reset_and_go_home()


def run() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    run()
