"""Variantes de alias de una ruta para las pruebas de identidad (hooks/README.md § "Rutas del dev: identidad y
escritura").

    from _alias import alias_variants
    for variante, tipo, ruta in alias_variants(self, target):
        with self.subTest(variante=variante):
            ...   # el resultado declarado para `tipo` («enlace» o «grafia»)

`target` debe existir (archivo o carpeta, al nivel que la prueba quiera probar). Cada variante entregada cumple
`os.path.samefile(ruta, target)` con una grafía distinta; la que la máquina no permite se omite con su motivo
(un subTest marcado como omitido y la entrada en `.omitidas` del resultado). En Windows, la prueba falla si no
corrió ninguna de `8.3`, `subst` o `unc`: `mayusculas` sola no distingue código viejo de nuevo. Lo que se crea
(enlaces, la unidad `subst`) se quita al terminar la prueba; una unidad `subst` que sigue montada hace fallar la
prueba.

| Variante     | Tipo    | Cómo                                   | Se omite si                                  |
|--------------|---------|----------------------------------------|----------------------------------------------|
| symlink      | enlace  | os.symlink                             | sin privilegio de enlaces                    |
| junction     | enlace  | _winapi.CreateJunction (carpetas)      | no es Windows o `target` es archivo          |
| 8.3          | grafia  | GetShortPathNameW                      | la ruta corta sale igual a la larga          |
| subst        | grafia  | subst <letra>: <carpeta>, de Z: atrás  | no es Windows o no hay letra libre           |
| unc          | grafia  | \\\\localhost\\<unidad>$\\...          | el recurso administrativo no responde        |
| mayusculas   | grafia  | swapcase                               | el volumen distingue mayúsculas              |
"""
import os
import shutil
import string
import subprocess
import sys
import tempfile
import unittest

ENLACE = "enlace"
GRAFIA = "grafia"
DISCRIMINANTES = ("8.3", "subst", "unc")
WINDOWS = sys.platform == "win32"


class Omitida(Exception):
    """La máquina no permite la variante; el mensaje es el motivo."""


class Variantes(list):
    """Lista de (variante, tipo, ruta_alias); `omitidas` = {variante: motivo}."""

    def __init__(self):
        super().__init__()
        self.omitidas = {}


# --------------------------------------------------------------------------- subst

def subst_montadas():
    """Letras montadas con `subst` (de su salida sin argumentos: «Z:\\: => C:\\...»)."""
    # subst escribe en la página OEM cuando su salida va a una tubería, no en la ANSI que usaría text=True; solo se
    # lee la letra, así que reemplazar un byte que la página no defina no cambia el resultado.
    salida = subprocess.run(["subst"], capture_output=True, encoding="oem", errors="replace").stdout
    return {linea[0].upper() for linea in salida.splitlines() if len(linea) > 1 and linea[1] == ":"}


def _letras_libres():
    import ctypes
    ocupadas = ctypes.windll.kernel32.GetLogicalDrives()
    return [L for L in reversed(string.ascii_uppercase[3:]) if not ocupadas & (1 << (ord(L) - ord("A")))]


def _subst_desmontar(letra):
    subprocess.run(["subst", letra + ":", "/d"], capture_output=True, encoding="oem", errors="replace")


def _verificar_desmontada(test_case, letra):
    _subst_desmontar(letra)
    if letra in subst_montadas():
        test_case.fail(f"la unidad subst {letra}: sigue montada tras desmontarla")


# --------------------------------------------------------------------------- creadores

def _carpeta_enlaces(test_case):
    carpeta = tempfile.mkdtemp(prefix="neb-alias-")
    test_case.addCleanup(shutil.rmtree, carpeta, True)
    return carpeta


def _symlink(test_case, target):
    ruta = os.path.join(_carpeta_enlaces(test_case), "symlink")
    try:
        os.symlink(target, ruta, target_is_directory=os.path.isdir(target))
    except (OSError, NotImplementedError) as e:
        codigo = getattr(e, "winerror", None) or getattr(e, "errno", None)
        raise Omitida(f"sin privilegio de enlaces ({type(e).__name__} {codigo})")
    test_case.addCleanup(_quitar_enlace, ruta)
    return ruta


def _junction(test_case, target):
    if not WINDOWS:
        raise Omitida("no es Windows")
    if not os.path.isdir(target):
        raise Omitida("`target` es un archivo: una junction solo apunta a carpetas")
    import _winapi
    ruta = os.path.join(_carpeta_enlaces(test_case), "junction")
    try:
        _winapi.CreateJunction(target, ruta)
    except OSError as e:
        raise Omitida(f"no se pudo crear la junction ({e})")
    test_case.addCleanup(_quitar_enlace, ruta)
    return ruta


def _quitar_enlace(ruta):
    try:
        os.rmdir(ruta)
    except OSError:
        try:
            os.unlink(ruta)
        except OSError:
            pass


def _corta(test_case, target):
    if not WINDOWS:
        raise Omitida("no es Windows")
    import ctypes
    buf = ctypes.create_unicode_buffer(32768)
    n = ctypes.windll.kernel32.GetShortPathNameW(target, buf, len(buf))
    if not n or buf.value == target:
        raise Omitida("la ruta corta sale igual a la larga (nombres 8.3 desactivados en el volumen)")
    return buf.value


def _subst(test_case, target):
    if not WINDOWS:
        raise Omitida("no es Windows")
    carpeta = target if os.path.isdir(target) else os.path.dirname(target)
    for letra in _letras_libres():
        r = subprocess.run(["subst", letra + ":", carpeta], capture_output=True, encoding="oem", errors="replace")
        if r.returncode == 0:
            # La limpieza va antes de leer la salida: si no muestra la letra, la unidad igual quedó montada.
            test_case.addCleanup(_verificar_desmontada, test_case, letra)
            if letra not in subst_montadas():
                raise Omitida(f"subst montó {letra}: pero su salida no la muestra")
            raiz = letra + ":\\"
            return raiz if carpeta == target else os.path.join(raiz, os.path.basename(target))
    raise Omitida("no hay letra libre para subst")


def _unc(test_case, target):
    if not WINDOWS:
        raise Omitida("no es Windows")
    unidad, resto = os.path.splitdrive(os.path.abspath(target))
    if len(unidad) != 2 or unidad[1] != ":":
        raise Omitida("`target` no está en una unidad con letra")
    ruta = "\\\\localhost\\" + unidad[0] + "$" + resto
    try:
        os.stat(ruta)
    except OSError as e:
        raise Omitida(f"el recurso administrativo no responde ({e})")
    return ruta


def _mayusculas(test_case, target):
    ruta = target.swapcase()
    if ruta == target:
        raise Omitida("la ruta no tiene letras")
    try:
        mismo = os.path.samefile(ruta, target)
    except OSError:
        mismo = False
    if not mismo:
        raise Omitida("el volumen distingue mayúsculas")
    return ruta


# (variante, tipo, creador). Las pruebas del helper sustituyen creadores para sembrar omisiones.
_CREADORES = (
    ("symlink", ENLACE, _symlink),
    ("junction", ENLACE, _junction),
    ("8.3", GRAFIA, _corta),
    ("subst", GRAFIA, _subst),
    ("unc", GRAFIA, _unc),
    ("mayusculas", GRAFIA, _mayusculas),
)


def _omitir(test_case, variante, motivo):
    """Un subTest omitido con su motivo; fuera de una corrida de unittest (sin `_outcome`), nada."""
    try:
        with test_case.subTest(variante=variante):
            test_case.skipTest(motivo)
    except unittest.SkipTest:
        pass


def alias_variants(test_case, target):
    """Variantes de alias de `target` (que debe existir): `Variantes` de (variante, tipo, ruta_alias)."""
    target = os.path.abspath(target)
    if not os.path.lexists(target):
        raise ValueError(f"alias_variants: {target} no existe")
    resultado = Variantes()
    for variante, tipo, crear in _CREADORES:
        try:
            ruta = crear(test_case, target)
            if ruta == target:
                raise Omitida("la variante sale con la misma grafía que `target`")
            try:
                mismo = os.path.samefile(ruta, target)
            except OSError as e:
                raise Omitida(f"no verifica samefile ({e})")
            if not mismo:
                raise Omitida("no verifica samefile: nombra otro archivo")
        except Omitida as e:
            resultado.omitidas[variante] = str(e)
            _omitir(test_case, variante, f"{variante}: {e}")
            continue
        resultado.append((variante, tipo, ruta))
    if WINDOWS and not any(v in DISCRIMINANTES for v, _t, _r in resultado):
        test_case.fail("alias_variants: no corrió ninguna variante discriminante (8.3, subst, unc): "
                       + "; ".join(f"{v}: {m}" for v, m in resultado.omitidas.items()))
    return resultado
