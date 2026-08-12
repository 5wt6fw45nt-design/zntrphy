"""Estado de sesión compartido entre pantallas de la GUI.

Vive solo en memoria durante la ejecución de la app — nada se persiste a
disco salvo que el usuario lo pida explícitamente desde la pantalla de
exportación (cifrado con PIN, ver `keygen.crypto_at_rest`)."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SessionState:
    # Flujo actual: "singlesig" o "multisig"
    flow: str | None = None

    # Recolección de entropía suplementaria (opcional)
    supplement: bytes | None = None

    # Semilla en construcción (single-sig, o UN cosigner en modo coordinador)
    word_count: int = 24
    mnemonic: str | None = None
    passphrase: str = ""

    # Multisig
    multisig_mode: str | None = None  # "coordinador" o "conveniencia"
    script_type: str = "wsh"  # multisig: "wsh" o "sh_wsh"
    m: int = 2
    n: int = 3
    cosigners: list = field(default_factory=list)  # CosignerInfo acumulados (modo coordinador)
    convenience_result: object = None  # ConvenienceModeResult (modo conveniencia)

    # Resultado final a mostrar en la pantalla de resumen
    singlesig_result: object = None
    multisig_result: object = None

    def reset(self) -> None:
        self.__init__()
