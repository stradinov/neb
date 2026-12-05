"""
Migración guiada de neb 8.5.0: ofrece quitar de la raíz del settings.json de usuario el
`"autoCompactWindow": 500000` que la plantilla de neb trajo de 6.30.0 a 8.4.0.

Desde 8.5.0 neb sigue el `auto` de Claude Code (supuesto R23 de methodology/platform-assumptions.md) y la
plantilla ya no trae la llave. Quien la copió la conserva, y la llave no dice si viene de la plantilla o si el dev
la eligió: por eso el paso pide al dev y nunca corre solo. No deja archivo de respaldo (un paso libre con respaldo
correría sin preguntar): lo que quita es una constante y su `detalle` dice cómo volver.

Prompt: migrations/8.5.0.md. Formato: migrations/README.md.
"""

import json
import os
import sys

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
_LIB = os.path.join(_ROOT, "hooks", "lib")
if _LIB not in sys.path:
    sys.path.insert(0, _LIB)

import _machine  # noqa: E402
from _guided import GuidedStep  # noqa: E402

KEY = "autoCompactWindow"
TEMPLATE_VALUE = 500000
_SIN_CAMBIO = "la raíz de settings.json ya no trae `autoCompactWindow` en 500000"


def _has_template_value(data):
    """La raíz trae la llave con el entero exacto de la plantilla: ni bool, ni float (500000.0), ni cadena."""
    if not isinstance(data, dict):
        return False
    value = data.get(KEY)
    return type(value) is int and value == TEMPLATE_VALUE


def _detectar(ctx):
    """Solo lee el settings.json del dir de configuración (ni settings.local.json ni los de proyecto). Sin
    archivo, ilegible, sin ser JSON o sin ser un objeto: False. Un settings que no parsea no es un fallo de esta
    migración (Claude Code ya lo avisa), y un error de detección dejaría el paso en el menú sin «Aplicarlo»."""
    try:
        with open(ctx.settings_path(), encoding="utf-8-sig") as fh:
            data = json.load(fh)
    except (OSError, ValueError, RecursionError):
        return False
    return _has_template_value(data)


def _aplicar(ctx):
    """Quita la llave con update_json, que verifica que solo esa clave raíz cambió y escribe en el destino real
    si el settings es un enlace. Si la llave ya no está con ese valor, no escribe."""
    path = ctx.settings_path()
    if not os.path.isfile(path):
        return {"estado": "sin-cambio", "detalle": "no hay settings.json"}
    ut = _machine._usage_tracker()

    def mutate(data):
        if not _has_template_value(data):
            raise ValueError(_SIN_CAMBIO)          # update_json no escribe
        del data[KEY]
        return [(KEY, None, ut.DELETE)]

    _changes, err = ut.update_json(path, mutate)
    if err == _SIN_CAMBIO:
        return {"estado": "sin-cambio", "detalle": _SIN_CAMBIO}
    if err:
        return {"estado": "fallo", "detalle": "settings.json quedó intacto: " + err}
    return {"detalle": "quitada `autoCompactWindow` (500000) de la raíz de settings.json; rige en las sesiones "
                       "nuevas. Para volver, agrega \"autoCompactWindow\": 500000 en la raíz"}


STEPS = [
    GuidedStep("quitar-tope-500k",
               "Quitar autoCompactWindow: 500000 de settings.json (la compactación sigue el auto de Claude Code)",
               detectar=_detectar, aplicar=_aplicar),
]
