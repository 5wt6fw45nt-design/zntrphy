"""Tests de higiene de memoria (wipe) y portapapeles con auto-limpieza."""
import tkinter as tk

import pytest

from keygen.util import clipboard_guard, memory_hygiene


def test_wipe_zeroes_buffer():
    buf = bytearray(b"secreto!")
    memory_hygiene.wipe(buf)
    assert buf == bytearray(len(buf))


def test_wipe_empty_buffer_noop():
    buf = bytearray()
    memory_hygiene.wipe(buf)  # no debe lanzar
    assert buf == bytearray()


def test_wipe_preserves_length():
    buf = bytearray(32)
    buf[:] = b"x" * 32
    memory_hygiene.wipe(buf)
    assert len(buf) == 32
    assert all(b == 0 for b in buf)


@pytest.fixture
def tk_root():
    try:
        root = tk.Tk()
    except tk.TclError as e:
        pytest.skip(f"No hay display disponible para tkinter: {e}")
    root.withdraw()
    yield root
    root.destroy()


def test_copy_with_autoclear_sets_clipboard(tk_root):
    clipboard_guard.copy_with_autoclear(tk_root, "dato-publico-de-prueba", seconds=9999)
    tk_root.update()
    assert tk_root.clipboard_get() == "dato-publico-de-prueba"


def test_clear_if_unchanged_clears_matching_content(tk_root):
    tk_root.clipboard_clear()
    tk_root.clipboard_append("valor-x")
    tk_root.update()
    clipboard_guard._clear_if_unchanged(tk_root, "valor-x")
    tk_root.update()
    with pytest.raises(tk.TclError):
        tk_root.clipboard_get()


def test_clear_if_unchanged_leaves_different_content(tk_root):
    tk_root.clipboard_clear()
    tk_root.clipboard_append("otro-valor-copiado-despues")
    tk_root.update()
    # El texto que "esperábamos" limpiar ya no es lo que hay en el portapapeles.
    clipboard_guard._clear_if_unchanged(tk_root, "valor-x")
    tk_root.update()
    assert tk_root.clipboard_get() == "otro-valor-copiado-despues"
