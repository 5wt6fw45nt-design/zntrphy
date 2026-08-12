"""Borrado "best effort" de material sensible en memoria.

IMPORTANTE — límite honesto de lo que esto garantiza: en CPython, los
objetos `str`/`bytes` son inmutables y no se pueden sobrescribir; solo un
`bytearray` (mutable) puede borrarse in-place, y aun así el recolector de
basura, la paginación a swap, o copias intermedias creadas por la propia
librería criptográfica pueden dejar restos en memoria que este código no
controla. `wipe()` reduce la ventana de exposición del material derivado
(ej. la clave de AES inmediatamente después de usarla), pero NO es una
garantía criptográfica de borrado seguro. Para eso, la recomendación real
es correr la app desde un sistema operativo "live" (Tails, Ubuntu en USB)
que no persista nada más allá de la sesión — ver el manual."""
from __future__ import annotations


def wipe(buf: bytearray) -> None:
    """Sobrescribe `buf` con ceros in-place. No hace nada si `buf` está vacío."""
    for i in range(len(buf)):
        buf[i] = 0
