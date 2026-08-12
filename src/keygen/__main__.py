"""Punto de entrada del producto: lanza la GUI (la interfaz para el
comprador final). El harness de desarrollo/QA vive en `keygen.cli`,
ejecutable por separado con `python -m keygen.cli`."""
from .gui.app import run

if __name__ == "__main__":
    run()
