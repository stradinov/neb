#!/usr/bin/env python3
"""test_sqlite_uri.py — la URI con que Neb abre una base SQLite (8.11.0, PD-1014).

`_migrations.sqlite_uri` arma la URI `file:` de una ruta: quita el prefijo `\\\\?\\` (o `\\\\?\\UNC\\`), escapa con
`quote` y pone una ruta UNC a cuatro barras. `Path.as_uri()` daba `file://localhost/c%24/…` con una ruta UNC y
`file://%3F/…` con una de prefijo `\\\\?\\`, y SQLite no abría ninguna de las dos.

  • open_readonly en la variante `unc` de alias_variants: abre, lee y rechaza escrituras
  • open_readonly con prefijo `\\\\?\\` y `\\\\?\\UNC\\`; un nombre con espacio, `#`, `%` y `ñ` (y `?` donde cabe)
  • el respaldo declarado de una migración guiada (_guided._check_declared_backup) en una ruta UNC
  • ningún `.py` de hooks/ (fuera de tests/), de bootstrap/ ni de migrations/ arma una URI de SQLite con `as_uri()`,
    salvo las dos migraciones guiadas publicadas que 8.11.0 no cambia (7.3.0 y 7.4.0)

La variante `_relax_axis_step` en UNC (mode=rw) vive en test_migrations_db.py (TestReparacionMinimaDelPaso3).

Framework: unittest (stdlib).
  py -m unittest discover -s hooks/tests -p test_sqlite_uri.py
"""
import glob
import os
import posixpath
import shutil
import sqlite3
import sys
import tempfile
import time
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
NEB_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "lib"))

import _sin_registro  # noqa: E402,F401 — sin el registro real de Windows
import _entorno  # noqa: E402,F401 — quita NEB_DATA
import _guided  # noqa: E402
import _machine  # noqa: E402
import _migrations  # noqa: E402
from _alias import alias_variants  # noqa: E402

WINDOWS = sys.platform == "win32"


def _base(path):
    """Base de un solo archivo (journal_mode=DELETE, el de omisión) con una fila."""
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE t (a TEXT)")
    con.execute("INSERT INTO t VALUES ('fila')")
    con.commit()
    con.close()


def _unc(test_case, target):
    """La variante `unc` de alias_variants; salta la prueba si la máquina no la permite."""
    variantes = alias_variants(test_case, target)
    for variante, _tipo, ruta in variantes:
        if variante == "unc":
            return ruta
    test_case.skipTest("variante unc omitida: %s" % variantes.omitidas.get("unc", "sin motivo"))


class TestOpenReadonly(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="neb-test-uri-")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def _solo_lectura(self, con):
        self.assertIsNotNone(con, "open_readonly no abrió la base")
        try:
            self.assertEqual(con.execute("SELECT a FROM t").fetchall(), [("fila",)])
            with self.assertRaises(sqlite3.OperationalError):
                con.execute("INSERT INTO t VALUES ('x')")
        finally:
            con.close()

    def test_critico_ruta_unc(self):
        db = os.path.join(self.dir, "neb.db")
        _base(db)
        self._solo_lectura(_migrations.open_readonly(_unc(self, db)))

    @unittest.skipUnless(WINDOWS, "el prefijo \\\\?\\ es de Windows")
    def test_critico_prefijo_de_ruta_larga(self):
        db = os.path.join(self.dir, "neb.db")
        _base(db)
        unidad, resto = os.path.splitdrive(os.path.abspath(db))
        with self.subTest("\\\\?\\<unidad>"):
            self._solo_lectura(_migrations.open_readonly("\\\\?\\" + os.path.abspath(db)))
        unc = "\\\\?\\UNC\\localhost\\" + unidad[0] + "$" + resto
        with self.subTest("\\\\?\\UNC"):
            try:
                os.stat(unc)
            except OSError as e:
                self.skipTest("el recurso administrativo no responde (%s)" % e)
            self._solo_lectura(_migrations.open_readonly(unc))
        with self.subTest("\\\\?\\unc (normcase)"):     # _guided pasa la ruta por normcase: el prefijo llega en minúsculas
            try:
                os.stat(os.path.normcase(unc))
            except OSError as e:
                self.skipTest("el recurso administrativo no responde (%s)" % e)
            self._solo_lectura(_migrations.open_readonly(os.path.normcase(unc)))

    def test_nombre_con_caracteres_que_la_uri_escapa(self):
        # Guarda de regresión: hoy pasa (Path.as_uri() escapa); cae si sqlite_uri omite el quote: `%20` se leería como
        # espacio y `#` cortaría la ruta.
        nombre = "a b #1 %20 ñ" + ("" if WINDOWS else " ?") + ".db"
        db = os.path.join(self.dir, nombre)
        _base(db)
        self._solo_lectura(_migrations.open_readonly(db))

    def test_sqlite_uri_abre_con_la_consulta_que_recibe(self):
        nombre = "a b #1 %20 ñ" + ("" if WINDOWS else " ?") + ".db"
        db = os.path.join(self.dir, nombre)
        _base(db)
        con = sqlite3.connect(_migrations.sqlite_uri(db, "mode=ro"), uri=True)
        self._solo_lectura(con)
        with self.assertRaises(sqlite3.OperationalError):    # mode=ro no crea el archivo
            sqlite3.connect(_migrations.sqlite_uri(os.path.join(self.dir, "no-existe.db"), "mode=ro"), uri=True)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "no-existe.db")))

    @unittest.skipUnless(WINDOWS, "rutas de Windows")
    def test_forma_de_la_uri_en_windows(self):
        casos = {
            "C:\\a b\\x#.db": "file:///C:/a%20b/x%23.db?mode=ro",
            "\\\\?\\C:\\a\\x.db": "file:///C:/a/x.db?mode=ro",
            "\\\\srv\\sh\\x.db": "file:////srv/sh/x.db?mode=ro",
            "\\\\?\\UNC\\srv\\sh\\x.db": "file:////srv/sh/x.db?mode=ro",
            "\\\\?\\unc\\srv\\sh\\x.db": "file:////srv/sh/x.db?mode=ro",
        }
        for ruta, uri in casos.items():
            with self.subTest(ruta):
                self.assertEqual(_migrations.sqlite_uri(ruta, "mode=ro"), uri)

    def test_forma_de_la_uri_en_posix(self):
        # Corre en todo sistema: `os` de _migrations con el separador y las rutas de POSIX, y el fsencode de POSIX
        # (surrogateescape), que en Windows es otro.
        posix = types.SimpleNamespace(sep="/", path=posixpath, fsencode=lambda s: s.encode("utf-8", "surrogateescape"))
        casos = {
            "/t/a b/x\\y?.db": "file:///t/a%20b/x%5Cy%3F.db?mode=ro",
            "//srv/x.db": "file:////srv/x.db?mode=ro",               # sin autoridad vacía, `srv` sería la autoridad
            "/home/jos\udce9/x.db": "file:///home/jos%E9/x.db?mode=ro",  # byte 0xE9 que no es UTF-8
        }
        with mock.patch.object(_migrations, "os", posix):
            for ruta, uri in casos.items():
                with self.subTest(ruta):
                    self.assertEqual(_migrations.sqlite_uri(ruta, "mode=ro"), uri)


class TestRespaldoDeclaradoEnRutaUnc(unittest.TestCase):
    """_guided._check_declared_backup abre el respaldo con mode=ro&immutable=1 para su integrity_check."""

    def test_critico_respaldo_en_ruta_unc(self):
        home = tempfile.mkdtemp(prefix="neb-test-uri-home-")
        self.addCleanup(shutil.rmtree, home, True)
        os.makedirs(os.path.join(home, ".claude"))
        unc_home = _unc(self, home)
        ctx = _machine.Ctx(unc_home, user_env={}, data_dir=os.path.join(unc_home, ".neb"))
        started = time.time() - 5
        _base(os.path.join(home, ".claude", "respaldo.db"))
        motivo = _guided._check_declared_backup(ctx, os.path.join(ctx.claude_dir, "respaldo.db"), started, set())
        self.assertIsNone(motivo)

    @unittest.skipUnless(WINDOWS, "el prefijo \\\\?\\UNC\\ es de Windows")
    def test_critico_respaldo_con_prefijo_unc(self):
        # _guided abre la ruta que dio normcase(realpath()): el prefijo llega como `\\?\unc\`.
        home = tempfile.mkdtemp(prefix="neb-test-uri-home-")
        self.addCleanup(shutil.rmtree, home, True)
        os.makedirs(os.path.join(home, ".claude"))
        unidad, resto = os.path.splitdrive(os.path.abspath(home))
        pref_home = "\\\\?\\UNC\\localhost\\" + unidad[0] + "$" + resto
        try:
            os.stat(pref_home)
        except OSError as e:
            self.skipTest("el recurso administrativo no responde (%s)" % e)
        ctx = _machine.Ctx(pref_home, user_env={}, data_dir=os.path.join(pref_home, ".neb"))
        started = time.time() - 5
        _base(os.path.join(home, ".claude", "respaldo.db"))
        motivo = _guided._check_declared_backup(ctx, os.path.join(ctx.claude_dir, "respaldo.db"), started, set())
        self.assertIsNone(motivo)


def _uris_con_as_uri(texto):
    """Números de línea (desde 1) donde `as_uri()` arma una URI de SQLite: con `mode=` o `uri=True` en la misma línea o
    en las dos siguientes."""
    lineas = texto.splitlines()
    return [i + 1 for i, linea in enumerate(lineas)
            if "as_uri()" in linea and any(m in "\n".join(lineas[i:i + 3]) for m in ("mode=", "uri=True"))]


MUESTRA = '''con = sqlite3.connect(Path(p).as_uri() + "?mode=ro", uri=True)
uri = Path(p).as_uri()
con = sqlite3.connect(uri + "?mode=rw",
                      uri=True)
enlace = Path(p).as_uri()   # no es de SQLite


'''


class TestSinAsUri(unittest.TestCase):

    def test_detector(self):
        self.assertEqual(_uris_con_as_uri(MUESTRA), [1, 2])

    # Las dos migraciones guiadas publicadas que abren la base con as_uri(): 8.11.0 no las cambia (su efecto en una ruta
    # UNC lo declara el CHANGELOG). Una migración nueva con as_uri() cae aquí, y también si una de estas desaparece.
    PERMITIDOS = {"migrations/7.3.0.py:257", "migrations/7.4.0.py:75"}

    def test_ningun_sitio_arma_la_uri_con_as_uri(self):
        archivos = [p for p in glob.glob(os.path.join(NEB_ROOT, "hooks", "**", "*.py"), recursive=True)
                    if os.path.join("hooks", "tests") not in p]
        archivos += glob.glob(os.path.join(NEB_ROOT, "bootstrap", "**", "*.py"), recursive=True)
        migraciones = glob.glob(os.path.join(NEB_ROOT, "migrations", "*.py"))
        self.assertGreater(len(migraciones), 0, "no recorrió migrations/")
        archivos += migraciones
        hallazgos = []
        for path in archivos:
            with open(path, encoding="utf-8") as f:
                rel = os.path.relpath(path, NEB_ROOT).replace(os.sep, "/")
                hallazgos += ["%s:%d" % (rel, n) for n in _uris_con_as_uri(f.read())]
        self.assertEqual(sorted(hallazgos), sorted(self.PERMITIDOS))


if __name__ == "__main__":
    unittest.main()
