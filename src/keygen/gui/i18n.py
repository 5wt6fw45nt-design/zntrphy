"""Traducciones de la GUI (español/inglés).

`t(app, key, **kwargs)` busca `key` en el idioma actual de `app.language`
("es" por default) y aplica `.format(**kwargs)` si se pasan argumentos —
para los textos que llevan valores interpolados (contadores, nombres de
archivo, etc.). Si falta una clave en el idioma activo, cae a español; si
falta en ambos, devuelve la clave tal cual (para que un texto faltante sea
visible/debuggeable en vez de crashear la GUI)."""
from __future__ import annotations

DEFAULT_LANGUAGE = "es"

TRANSLATIONS: dict[str, dict[str, str]] = {
    "es": {
        "app.window_title": "ZNTRPHY: generador air-gapped de claves Bitcoin",
        "common.copy": "Copiar",
        "common.error": "Error",
        # welcome
        "welcome.title": "ZNTRPHY",
        "welcome.subtitle": (
            "Generador air-gapped de claves Bitcoin para autocustodia.\n"
            "Esta app nunca se conecta a internet. Genera todo sin conexión, en "
            "una máquina desconectada de la red si es posible, y verifica siempre "
            "los resultados antes de enviar fondos reales."
        ),
        "welcome.what_to_generate": "¿Qué quieres generar?",
        "welcome.singlesig_btn": "Billetera single-sig (una sola clave)",
        "welcome.multisig_btn": "Billetera multisig (varias claves, por ejemplo 2 de 3)",
        "welcome.about_btn": "Acerca de / Verificación",
        "welcome.last_word_btn": "Completar semilla (calcular última palabra)",
        "welcome.exit_btn": "Salir",
        "welcome.lang_toggle": "English",
        # entropy_collect
        "entropy.title": "Entropía adicional (opcional)",
        "entropy.subtitle": (
            "La app ya usa el generador de números aleatorios seguro del sistema "
            "operativo, que por sí solo es suficiente. Si además quieres aportar "
            "tu propia entropía (tiradas de dado, movimiento del ratón), se "
            "combina mediante XOR: solo puede sumar seguridad, nunca restarla."
        ),
        "entropy.word_count_label": "Cantidad de palabras de la frase semilla:",
        "entropy.dice_label": "Tiradas de dado (dígitos del 1 al 6, separados como quieras):",
        "entropy.dice_bits_label": "Bits aportados por los dados: {bits:.1f}",
        "entropy.mouse_label": "Movimiento del ratón (muévelo dentro del recuadro):",
        "entropy.mouse_count_label": "Muestras de ratón capturadas: {count}",
        "entropy.back_btn": "Atrás",
        "entropy.continue_btn": "Continuar",
        # seed_display
        "seed_display.title": "Tu frase semilla (BIP39)",
        "seed_display.subtitle": (
            "Anota estas palabras EN ORDEN, a mano, en papel (o metal). Nunca las "
            "escribas en un archivo digital, no las fotografíes, no las envíes por "
            "mensaje ni las guardes en la nube. Quien tenga estas palabras controla "
            "los fondos, sin excepción."
        ),
        "seed_display.back_btn": "Atrás",
        "seed_display.continue_btn": "Ya he anotado las palabras, continuar",
        # passphrase
        "passphrase.title": "Passphrase opcional (\"palabra 25\")",
        "passphrase.subtitle": (
            "Una passphrase adicional (distinta de las palabras de la semilla) "
            "protege los fondos incluso si alguien más obtiene tus palabras "
            "escritas. Es opcional, pero IMPORTANTE: si la olvidas, los fondos se "
            "pierden para siempre. Nadie puede recuperarla, ni siquiera nosotros."
        ),
        "passphrase.warning": (
            "Si activas la passphrase, anótala aparte de las palabras semilla, en "
            "un lugar distinto. Nunca la guardes junto con las palabras."
        ),
        "passphrase.checkbox": "Usar passphrase",
        "passphrase.label1": "Passphrase:",
        "passphrase.label2": "Confirmar passphrase:",
        "passphrase.back_btn": "Atrás",
        "passphrase.continue_btn": "Continuar",
        "passphrase.error_mismatch": "Las passphrases no coinciden.",
        "passphrase.error_empty": "La passphrase no puede estar vacía si la has activado.",
        # singlesig_summary
        "singlesig_summary.title": "Resumen: billetera single-sig",
        "singlesig_summary.subtitle": (
            "Verifica esta información importándola en tu wallet (Sparrow, "
            "Electrum, etc.) antes de recibir fondos reales. El descriptor de "
            "abajo es lo único que necesitas importar. No contiene tu semilla."
        ),
        "singlesig_summary.fingerprint_label": "Fingerprint de la clave raíz",
        "singlesig_summary.xpub_label": "xpub de la cuenta (m/84h/0h/0h)",
        "singlesig_summary.receive_label": "Descriptor de recepción",
        "singlesig_summary.change_label": "Descriptor de cambio",
        "singlesig_summary.addr0_label": "Primera dirección de recepción (índice 0)",
        "singlesig_summary.addr1_label": "Segunda dirección de recepción (índice 1)",
        "singlesig_summary.back_btn": "Volver al inicio",
        "singlesig_summary.export_btn": "Exportar (cifrado con PIN)",
        # multisig_mode
        "multisig_mode.title": "Multisig: elige el modo de coordinación",
        "multisig_mode.subtitle": (
            "Un multisig necesita las claves públicas de varios firmantes "
            "(cosigners) para construir el descriptor final. Hay dos formas de "
            "generarlas:"
        ),
        "multisig_mode.coord_title": "Modo coordinador (recomendado)",
        "multisig_mode.coord_body": (
            "Cada ejecución de la app genera UN solo firmante. Para construir el "
            "multisig final, reúnes la información pública (no la semilla) de "
            "cada firmante, obtenida en ejecuciones o máquinas separadas, en la "
            "pantalla de ensamblado. Ninguna ejecución ve más de una semilla: es "
            "la forma más segura si los firmantes son personas o dispositivos "
            "distintos."
        ),
        "multisig_mode.coord_btn": "Generar un firmante ahora",
        "multisig_mode.conv_title": "Modo conveniencia",
        "multisig_mode.conv_body": (
            "Genera TODAS las semillas de una sola vez, en esta misma ejecución. "
            "Útil solo si una única persona controla todos los firmantes (por "
            "ejemplo, tus propios dispositivos). Si esta máquina se viera "
            "comprometida, expondría todas las semillas generadas, aunque sea de "
            "forma transitoria."
        ),
        "multisig_mode.conv_warning": (
            "No uses este modo si los firmantes son personas distintas que no "
            "deberían compartir la misma ejecución o máquina."
        ),
        "multisig_mode.conv_btn": "Usar modo conveniencia",
        "multisig_mode.back_btn": "Atrás",
        # multisig_cosigner_result
        "cosigner_result.title": "Tu firmante (cosigner): información pública",
        "cosigner_result.subtitle": (
            "Comparte SOLO este bloque (fingerprint, xpub y ruta) con quien vaya "
            "a ensamblar el multisig, por ejemplo copiándolo a un archivo de "
            "texto y pasándolo por un medio distinto de esta misma máquina. "
            "Nunca compartas tu frase semilla."
        ),
        "cosigner_result.copy_btn": "Copiar al portapapeles",
        "cosigner_result.back_btn": "Volver al inicio",
        "cosigner_result.assemble_btn": "Ir a ensamblar cosigners",
        # multisig_assemble
        "assemble.title": "Ensamblar multisig",
        "assemble.subtitle": (
            "Agrega la información pública de cada cosigner (la que se comparte "
            "desde la pantalla anterior, en cada máquina o ejecución distinta) "
            "hasta tener a todos los firmantes, y después elige cuántas firmas "
            "hacen falta."
        ),
        "assemble.paste_label": "Pegar información de otro cosigner (JSON):",
        "assemble.add_btn": "Agregar cosigner",
        "assemble.m_label": "Firmas necesarias (m):",
        "assemble.back_btn": "Volver al inicio",
        "assemble.assemble_btn": "Ensamblar descriptor",
        "assemble.cosigners_added": "Cosigners agregados: {n}",
        "assemble.error_invalid_json": "JSON de cosigner inválido: {error}",
        # multisig_convenience
        "convenience.title": "Multisig: modo conveniencia",
        "convenience.warning": (
            "Vas a generar TODAS las semillas en esta misma ejecución. Usa esto "
            "solo si una única persona o máquina de confianza controla todos los "
            "firmantes."
        ),
        "convenience.n_label": "Firmantes totales (n):",
        "convenience.m_label": "Firmas necesarias (m):",
        "convenience.words_label": "Palabras por semilla:",
        "convenience.back_btn": "Atrás",
        "convenience.generate_btn": "Generar",
        "convenience.error_mn": "Debe cumplirse 1 <= m <= n.",
        # multisig_convenience_seeds
        "convenience_seeds.title": "Tus semillas: modo conveniencia",
        "convenience_seeds.warning": (
            "Se generaron {n} semillas distintas, una por firmante. Anota CADA "
            "UNA por separado, en soportes distintos si es posible, y nunca las "
            "mezcles ni las guardes juntas en el mismo lugar."
        ),
        "convenience_seeds.signer_label": "Firmante {i}",
        "convenience_seeds.back_btn": "Volver al inicio",
        "convenience_seeds.continue_btn": "Ya he anotado todas las semillas, continuar",
        # multisig_summary
        "multisig_summary.title": "Resumen: multisig {m} de {n}",
        "multisig_summary.subtitle": (
            "Verifica esta información importando el descriptor en tu wallet "
            "(Sparrow, Electrum, etc.) antes de recibir fondos reales."
        ),
        "multisig_summary.receive_label": "Descriptor de recepción",
        "multisig_summary.change_label": "Descriptor de cambio",
        "multisig_summary.addr0_label": "Primera dirección de recepción (índice 0)",
        "multisig_summary.addr1_label": "Segunda dirección de recepción (índice 1)",
        "multisig_summary.back_btn": "Volver al inicio",
        "multisig_summary.export_btn": "Exportar (cifrado con PIN)",
        # export_pin
        "export.title": "Exportar (cifrado con PIN)",
        "export.subtitle": (
            "El archivo se cifra con Argon2id y AES-256-GCM usando el PIN que "
            "elijas aquí. Sin ese PIN, el archivo es inútil, y si lo olvidas, "
            "tampoco tú podrás recuperarlo."
        ),
        "export.warning": (
            "El PIN protege el archivo, no reemplaza anotar la semilla a mano. "
            "Guarda el PIN en un lugar distinto del archivo exportado."
        ),
        "export.pin_label": "PIN:",
        "export.confirm_label": "Confirmar PIN:",
        "export.back_btn": "Volver al inicio",
        "export.export_btn": "Cifrar y guardar archivo",
        "export.error_mismatch": "Los PIN no coinciden.",
        "export.error_pin_too_short": "El PIN debe tener al menos {min_length} caracteres.",
        "export.warning_weak_pin": (
            "Un PIN corto de solo números es más fácil de adivinar por fuerza "
            "bruta. Considera usar más caracteres, o mezclar letras y números."
        ),
        "export.dialog_title": "Guardar exportación cifrada",
        "export.file_type_label": "ZNTRPHY (cifrado)",
        "export.error_save_title": "Error al guardar",
        "export.error_save_body": "No se pudo escribir el archivo en:\n{path}\n\n{error}",
        "export.success_title": "Exportado",
        "export.success_saved": "Archivo guardado (cifrado) en:\n{path}",
        "export.success_warning_suffix": "\n\nAviso: {warning}",
        # last_word
        "last_word.title": "Completar la última palabra",
        "last_word.subtitle": (
            "Si ya generaste tus propias palabras por tu cuenta (por ejemplo, "
            "tirando dados a mano) y te falta la última, esta herramienta "
            "calcula qué palabras completan un checksum BIP39 válido. "
            "Escríbelas en el mismo orden exacto en el que las anotaste."
        ),
        "last_word.warning": (
            "Esto NO recupera una semilla perdida ni ajena. Solo funciona si "
            "ya tienes tus propias palabras, reales y correctas, en el orden "
            "correcto. Sin eso, esta herramienta no sirve de nada: no genera "
            "ni adivina entropía nueva, solo completa un checksum matemático."
        ),
        "last_word.input_label": (
            "Escribe o pega tus palabras, separadas por espacios "
            "(11, 14, 17, 20 o 23 palabras):"
        ),
        "last_word.calculate_btn": "Calcular palabras finales",
        "last_word.back_btn": "Atrás",
        "last_word.error_invalid_count": (
            "Se esperan 11, 14, 17, 20 o 23 palabras (para completar una "
            "semilla de 12/15/18/21/24). Escribiste {count}."
        ),
        "last_word.error_invalid_word": "'{word}' no es una palabra válida de la lista BIP39.",
        "last_word.results_title": "Se encontraron {count} palabras finales válidas.",
        "last_word.random_btn": "Elegir una al azar (recomendado)",
        "last_word.pick_manually_label": "O elige una tú mismo:",
        "last_word.use_btn": "Usar esta",
        "last_word.chosen_title": "Tu semilla completa",
        "last_word.chosen_subtitle": (
            "Anota la palabra elegida como última palabra de tu semilla, junto "
            "a las demás que ya tenías escritas. Verifica que quede en el "
            "orden correcto antes de seguir."
        ),
        "last_word.continue_singlesig_btn": "Continuar (single-sig)",
        "last_word.continue_multisig_btn": "Continuar (firmante multisig)",
        # about
        "about.title": "Acerca de / Verificación",
        "about.text": (
            "ZNTRPHY genera claves Bitcoin de forma completamente offline. "
            "El código fuente se incluye para que puedas auditarlo tú mismo o "
            "cualquier persona de confianza antes de usarlo con fondos reales.\n\n"
            "Cómo verificar que no hay conexión a internet:\n"
            "  • Ejecuta la app con el cable de red desconectado o el wifi apagado.\n"
            "  • Revisa el código fuente: ningún archivo importa módulos de red "
            "(socket, urllib, requests, etc.). Puedes confirmarlo tú mismo.\n"
            "  • Usa una herramienta de monitorización de red (Wireshark, Little "
            "Snitch, OpenSnitch) mientras la app se ejecuta: no debería verse "
            "ningún intento de conexión.\n\n"
            "Recomendación: para máxima seguridad, genera tus claves en una "
            "máquina dedicada, arrancada desde un sistema operativo \"live\" (por "
            "ejemplo, Tails o Ubuntu en USB) que nunca se conecte a internet.\n\n"
            "ZNTRPHY es una idea original del equipo de fnalysis.com.\n"
            "© fnalysis.com. Todos los derechos reservados."
        ),
        "about.back_btn": "Volver al inicio",
    },
    "en": {
        "app.window_title": "ZNTRPHY — Air-Gapped Bitcoin Key Generator",
        "common.copy": "Copy",
        "common.error": "Error",
        # welcome
        "welcome.title": "ZNTRPHY",
        "welcome.subtitle": (
            "Air-gapped Bitcoin key generator for self-custody.\n"
            "This app never connects to the internet. It generates everything "
            "offline, on a machine disconnected from the network if possible, and "
            "you should always verify the results before sending real funds."
        ),
        "welcome.what_to_generate": "What do you want to generate?",
        "welcome.singlesig_btn": "Single-sig wallet (one key)",
        "welcome.multisig_btn": "Multisig wallet (multiple keys, e.g. 2-of-3)",
        "welcome.about_btn": "About / Verification",
        "welcome.last_word_btn": "Complete seed (compute last word)",
        "welcome.exit_btn": "Exit",
        "welcome.lang_toggle": "Español",
        # entropy_collect
        "entropy.title": "Additional entropy (optional)",
        "entropy.subtitle": (
            "The app already uses the operating system's secure random number "
            "generator, which is sufficient on its own. If you also want to "
            "contribute your own entropy (dice rolls, mouse movement), it's "
            "combined via XOR: it can only add security, never remove it."
        ),
        "entropy.word_count_label": "Number of words in the seed phrase:",
        "entropy.dice_label": "Dice rolls (digits 1-6, separated however you like):",
        "entropy.dice_bits_label": "Bits contributed by dice: {bits:.1f}",
        "entropy.mouse_label": "Mouse movement (move it inside the box):",
        "entropy.mouse_count_label": "Mouse samples captured: {count}",
        "entropy.back_btn": "Back",
        "entropy.continue_btn": "Continue",
        # seed_display
        "seed_display.title": "Your seed phrase (BIP39)",
        "seed_display.subtitle": (
            "Write down these words IN ORDER, by hand, on paper (or metal). Never "
            "type them into a digital file, never photograph them, never send them "
            "by message or store them in the cloud. Whoever has these words "
            "controls the funds, no exceptions."
        ),
        "seed_display.back_btn": "Back",
        "seed_display.continue_btn": "I've written down the words, continue",
        # passphrase
        "passphrase.title": "Optional passphrase (\"25th word\")",
        "passphrase.subtitle": (
            "An additional passphrase (different from the seed words) protects "
            "the funds even if someone else obtains your written-down words. It's "
            "optional, but IMPORTANT: if you forget it, the funds are lost forever "
            "— no one can recover it, not even us."
        ),
        "passphrase.warning": (
            "If you enable the passphrase, write it down separately from the seed "
            "words, in a different place. Never store it together with the words."
        ),
        "passphrase.checkbox": "Use passphrase",
        "passphrase.label1": "Passphrase:",
        "passphrase.label2": "Confirm passphrase:",
        "passphrase.back_btn": "Back",
        "passphrase.continue_btn": "Continue",
        "passphrase.error_mismatch": "The passphrases don't match.",
        "passphrase.error_empty": "The passphrase can't be empty if you enabled it.",
        # singlesig_summary
        "singlesig_summary.title": "Summary — Single-sig wallet",
        "singlesig_summary.subtitle": (
            "Verify this information by importing it into your wallet (Sparrow, "
            "Electrum, etc.) before receiving real funds. The descriptor below is "
            "all you need to import — it doesn't contain your seed."
        ),
        "singlesig_summary.fingerprint_label": "Root key fingerprint",
        "singlesig_summary.xpub_label": "Account xpub (m/84h/0h/0h)",
        "singlesig_summary.receive_label": "Receive descriptor",
        "singlesig_summary.change_label": "Change descriptor",
        "singlesig_summary.addr0_label": "First receive address (index 0)",
        "singlesig_summary.addr1_label": "Second receive address (index 1)",
        "singlesig_summary.back_btn": "Back to start",
        "singlesig_summary.export_btn": "Export (PIN-encrypted)",
        # multisig_mode
        "multisig_mode.title": "Multisig — choose the coordination mode",
        "multisig_mode.subtitle": (
            "A multisig needs the public keys of several cosigners to build the "
            "final descriptor. There are two ways to generate them:"
        ),
        "multisig_mode.coord_title": "Coordinator mode (recommended)",
        "multisig_mode.coord_body": (
            "Each run of the app generates ONE cosigner only. To build the final "
            "multisig, you gather the public info (not the seed) of each cosigner "
            "— obtained from separate runs or machines — on the assembly screen. "
            "No single run ever sees more than one seed: this is the safest way if "
            "the cosigners are different people or devices."
        ),
        "multisig_mode.coord_btn": "Generate a cosigner now",
        "multisig_mode.conv_title": "Convenience mode",
        "multisig_mode.conv_body": (
            "Generates ALL the seeds at once, in this same run. Only useful if a "
            "single person controls all the cosigners (e.g. your own devices). If "
            "this machine were compromised, it would see every seed it generated, "
            "even if only transiently."
        ),
        "multisig_mode.conv_warning": (
            "Don't use this mode if the cosigners are different people who "
            "shouldn't share the same run/machine."
        ),
        "multisig_mode.conv_btn": "Use convenience mode",
        "multisig_mode.back_btn": "Back",
        # multisig_cosigner_result
        "cosigner_result.title": "Your cosigner — public info",
        "cosigner_result.subtitle": (
            "Share ONLY this block (fingerprint + xpub + path) with whoever is "
            "going to assemble the multisig — for example by copying it to a text "
            "file and passing it along through a channel other than this same "
            "machine. Never share your seed phrase."
        ),
        "cosigner_result.copy_btn": "Copy to clipboard",
        "cosigner_result.back_btn": "Back to start",
        "cosigner_result.assemble_btn": "Go assemble cosigners",
        # multisig_assemble
        "assemble.title": "Assemble multisig",
        "assemble.subtitle": (
            "Add each cosigner's public info (the block shared from the previous "
            "screen, from each separate machine/run) until you have every "
            "cosigner, then choose how many signatures are required."
        ),
        "assemble.paste_label": "Paste another cosigner's info (JSON):",
        "assemble.add_btn": "Add cosigner",
        "assemble.m_label": "Signatures required (m):",
        "assemble.back_btn": "Back to start",
        "assemble.assemble_btn": "Assemble descriptor",
        "assemble.cosigners_added": "Cosigners added: {n}",
        "assemble.error_invalid_json": "Invalid cosigner JSON: {error}",
        # multisig_convenience
        "convenience.title": "Multisig — convenience mode",
        "convenience.warning": (
            "You're about to generate ALL the seeds in this same run. Only use "
            "this if a single trusted person/machine controls every cosigner."
        ),
        "convenience.n_label": "Total cosigners (n):",
        "convenience.m_label": "Signatures required (m):",
        "convenience.words_label": "Words per seed:",
        "convenience.back_btn": "Back",
        "convenience.generate_btn": "Generate",
        "convenience.error_mn": "1 <= m <= n must hold.",
        # multisig_convenience_seeds
        "convenience_seeds.title": "Your seeds — convenience mode",
        "convenience_seeds.warning": (
            "{n} distinct seeds were generated, one per cosigner. Write down EACH "
            "ONE separately, on different media if possible, and never mix them "
            "or store them together in the same place."
        ),
        "convenience_seeds.signer_label": "Cosigner {i}",
        "convenience_seeds.back_btn": "Back to start",
        "convenience_seeds.continue_btn": "I've written down all the seeds, continue",
        # multisig_summary
        "multisig_summary.title": "Summary — {m}-of-{n} Multisig",
        "multisig_summary.subtitle": (
            "Verify this information by importing the descriptor into your wallet "
            "(Sparrow, Electrum, etc.) before receiving real funds."
        ),
        "multisig_summary.receive_label": "Receive descriptor",
        "multisig_summary.change_label": "Change descriptor",
        "multisig_summary.addr0_label": "First receive address (index 0)",
        "multisig_summary.addr1_label": "Second receive address (index 1)",
        "multisig_summary.back_btn": "Back to start",
        "multisig_summary.export_btn": "Export (PIN-encrypted)",
        # export_pin
        "export.title": "Export (PIN-encrypted)",
        "export.subtitle": (
            "The file is encrypted with Argon2id + AES-256-GCM using the PIN you "
            "choose here. Without that PIN the file is useless — but if you "
            "forget it, you won't be able to recover it either."
        ),
        "export.warning": (
            "The PIN protects the file, it doesn't replace writing down the seed "
            "by hand. Store the PIN somewhere different from the exported file."
        ),
        "export.pin_label": "PIN:",
        "export.confirm_label": "Confirm PIN:",
        "export.back_btn": "Back to start",
        "export.export_btn": "Encrypt and save file",
        "export.error_mismatch": "The PINs don't match.",
        "export.error_pin_too_short": "The PIN must be at least {min_length} characters long.",
        "export.warning_weak_pin": (
            "A short, digits-only PIN is easier to guess via brute force. "
            "Consider using more characters, or mixing letters and numbers."
        ),
        "export.dialog_title": "Save encrypted export",
        "export.file_type_label": "ZNTRPHY (encrypted)",
        "export.error_save_title": "Error saving",
        "export.error_save_body": "Could not write the file to:\n{path}\n\n{error}",
        "export.success_title": "Exported",
        "export.success_saved": "File saved (encrypted) at:\n{path}",
        "export.success_warning_suffix": "\n\nNote: {warning}",
        # last_word
        "last_word.title": "Complete the last word",
        "last_word.subtitle": (
            "If you already generated your own words on your own (for "
            "example, by rolling physical dice) and you're missing the last "
            "one, this tool computes which words complete a valid BIP39 "
            "checksum. Enter them in the exact same order you wrote them down."
        ),
        "last_word.warning": (
            "This does NOT recover a lost or someone else's seed. It only "
            "works if you already have your own real, correct words, in the "
            "correct order. Without that, this tool is useless: it doesn't "
            "generate or guess new entropy, it only completes a mathematical "
            "checksum."
        ),
        "last_word.input_label": (
            "Type or paste your words, separated by spaces "
            "(11, 14, 17, 20, or 23 words):"
        ),
        "last_word.calculate_btn": "Calculate final words",
        "last_word.back_btn": "Back",
        "last_word.error_invalid_count": (
            "Expected 11, 14, 17, 20, or 23 words (to complete a 12/15/18/21/24 "
            "word seed). You entered {count}."
        ),
        "last_word.error_invalid_word": "'{word}' is not a valid BIP39 wordlist word.",
        "last_word.results_title": "Found {count} valid final words.",
        "last_word.random_btn": "Pick one at random (recommended)",
        "last_word.pick_manually_label": "Or pick one yourself:",
        "last_word.use_btn": "Use this one",
        "last_word.chosen_title": "Your complete seed",
        "last_word.chosen_subtitle": (
            "Write down the chosen word as the last word of your seed, "
            "alongside the others you already wrote down. Double-check it's "
            "in the correct order before continuing."
        ),
        "last_word.continue_singlesig_btn": "Continue (single-sig)",
        "last_word.continue_multisig_btn": "Continue (multisig cosigner)",
        # about
        "about.title": "About / Verification",
        "about.text": (
            "ZNTRPHY generates Bitcoin keys completely offline. The source "
            "code is included so you — or anyone you trust — can audit it before "
            "using it with real funds.\n\n"
            "How to verify there's no internet connection:\n"
            "  • Run the app with the network cable unplugged or wifi off.\n"
            "  • Review the source code: no file imports networking modules "
            "(socket, urllib, requests, etc.) — you can confirm this yourself.\n"
            "  • Use a network-monitoring tool (Wireshark, Little Snitch, "
            "OpenSnitch) while the app runs: you shouldn't see any connection "
            "attempts.\n\n"
            "Recommendation: for maximum security, generate your keys on a "
            "dedicated machine, booted from a \"live\" operating system (e.g. "
            "Tails or Ubuntu on USB) that never connects to the internet.\n\n"
            "ZNTRPHY is an original idea by the fnalysis.com team.\n"
            "© fnalysis.com. All rights reserved."
        ),
        "about.back_btn": "Back to start",
    },
}


def t(app, key: str, **kwargs) -> str:
    lang = getattr(app, "language", DEFAULT_LANGUAGE)
    table = TRANSLATIONS.get(lang, TRANSLATIONS[DEFAULT_LANGUAGE])
    text = table.get(key) or TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key)
    return text.format(**kwargs) if kwargs else text
