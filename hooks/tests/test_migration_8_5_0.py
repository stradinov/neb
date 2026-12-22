#!/usr/bin/env python3
"""
test_migration_8_5_0.py — la migración guiada de neb 8.5.0 (migrations/8.5.0.py): ofrece quitar de la raíz del
settings.json de usuario el `"autoCompactWindow": 500000` de la plantilla de 6.30.0 a 8.4.0.

Cubre, con el árbol real y homes temporales:
  • la migración carga con su paso (quitar-tope-500k): libre, sin respaldo, clase «dev»;
  • detección: solo el entero 500000 exacto en la raíz del settings.json del dir de configuración (con y sin BOM);
    no otro número, ni float, cadena, bool o null, ni la llave dentro de modelSettings, ni settings.local.json, ni
    un archivo ausente, ilegible, que no parsea o cuya raíz no es un objeto;
  • clase dev de punta a punta: `apply --guiados` y `al-iniciar` no lo corren (queda en el menú); `apply --include`
    lo corre; `skip` lo saca de lo pendiente;
  • aplicar quita solo esa llave: el resto queda igual, byte a byte, en un archivo con la forma de json.dumps
    (con BOM, CRLF y tabulador); no deja respaldo ni temporal; el `detalle` no trae valores del settings;
  • si la llave ya no está con ese valor entre la detección y la escritura, el archivo no se reescribe;
  • error inyectado al reemplazar, y settings.json de solo lectura (Windows): el archivo queda intacto, sin
    temporal, y el paso sigue pendiente;
  • rutas del dev (hooks/README.md § "Rutas del dev: identidad y escritura"): cada variante de alias_variants
    sobre el dir de configuración, y un settings.json que es un enlace a otro archivo (se escribe en el destino
    y el enlace sigue siendo enlace).

Nunca toca ~/.claude, ~/.neb ni el settings.json reales.
  py -m unittest hooks.tests.test_migration_8_5_0
"""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import stat
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _sin_registro  # noqa: E402,F401 — sin el registro real de Windows
import _entorno  # noqa: E402,F401 — quita NEB_DATA: la carpeta de datos es la del home temporal
from _alias import ENLACE, alias_variants  # noqa: E402

NEB = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(NEB, "hooks", "lib"))

import _db_shared  # noqa: E402
import _guided  # noqa: E402
import _machine  # noqa: E402

V = "8.5.0"
STEP = "quitar-tope-500k"
KEY_ID = f"{V}:{STEP}"
SCHEMA = os.path.join(NEB, "hooks", "logbook-schema.sql")
CENTINELA = "centinela-que-no-sale"

BASE = {
    "autoUpdatesChannel": "stable",
    "autoCompactEnabled": True,
    "autoCompactWindow": 500000,
    "env": {"FOO_TOKEN": CENTINELA, "ñ": "á"},
    "modelSettings": {"claude-x": {"autoCompactWindow": "auto"}},
}


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


nm = _load("neb_migrate_850_test", os.path.join(NEB, "bootstrap", "neb-migrate.py"))


def _migration():
    migrations, errors = _guided.load(NEB)
    bad = [e for e in errors if e[0] == V + ".py"]
    if bad:
        raise AssertionError(f"8.5.0.py no carga: {bad}")
    for m in migrations:
        if m.version == V:
            return m
    raise AssertionError("no se encontró la migración 8.5.0")


def _step():
    return {s.id: s for s in _migration().steps}[STEP]


def _canon(data, indent=2, nl="\n", bom=False):
    """El texto como lo deja update_json: json.dumps con esa sangría, ese fin de línea y salto final."""
    text = json.dumps(data, indent=indent, ensure_ascii=False).replace("\n", nl) + nl
    return (b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8")


class FakeUserEnv:
    kind = "windows"

    def present_user(self, name):
        return False

    def present_machine(self, name):
        return False


class Base(unittest.TestCase):

    def setUp(self):
        p = mock.patch.dict(os.environ)
        p.start()
        self.addCleanup(p.stop)
        for k in ("CLAUDE_CONFIG_DIR", "CLAUDE_PROJECT_DIR", "NEB_HOME", "NEB_INTERNAL_SUBSESSION",
                  "CLAUDE_PREPROCESS_RECURSION"):
            os.environ.pop(k, None)
        self.home = tempfile.mkdtemp(prefix="neb-test-850-")
        self.addCleanup(shutil.rmtree, self.home, True)
        os.environ.update(HOME=self.home, USERPROFILE=self.home)
        self.claude = os.path.join(self.home, ".claude")
        os.makedirs(self.claude)
        self.data = os.path.join(self.home, ".neb")
        os.makedirs(self.data)
        self.db = os.path.join(self.data, "neb.db")
        self.settings = os.path.join(self.claude, "settings.json")
        self.env = FakeUserEnv()
        p = mock.patch.object(_machine, "default_user_env", lambda: self.env)
        p.start()
        self.addCleanup(p.stop)

    def ctx(self, config_dir=None):
        return _machine.Ctx(self.home, db_path=self.db, user_env=self.env, config_dir=config_dir)

    def put(self, raw, path=None):
        with open(path or self.settings, "wb") as fh:
            fh.write(raw if isinstance(raw, bytes) else raw.encode("utf-8"))

    def raw(self, path=None):
        with open(path or self.settings, "rb") as fh:
            return fh.read()

    def sin_llave(self):
        return {k: v for k, v in BASE.items() if k != "autoCompactWindow"}

    def sobrantes(self, folder=None):
        """Temporales de update_json y cualquier respaldo: no debe quedar ninguno."""
        tmp = [n for n in os.listdir(folder or self.claude) if n.endswith(".tmp")]
        backups = os.path.join(self.data, "backups")
        return tmp + (os.listdir(backups) if os.path.isdir(backups) else [])


class TestCarga(Base):

    def test_carga_con_su_paso_libre_sin_respaldo_y_clase_dev(self):
        steps = {s.id: s for s in _migration().steps}
        self.assertEqual(set(steps), {STEP})
        s = steps[STEP]
        self.assertFalse(s.catalog, "paso libre, no de catálogo")
        self.assertFalse(s.respaldo, "con respaldo correría solo")
        self.assertFalse(s.exclusivo)
        self.assertEqual(_guided.mode(self.ctx(), s), "dev")
        self.assertTrue(os.path.isfile(_migration().prompt or ""), "falta migrations/8.5.0.md")


class TestDeteccion(Base):

    def detecta(self, config_dir=None):
        return _step().detectar(self.ctx(config_dir))

    def test_critico_detecta_el_entero_exacto_en_la_raiz(self):
        self.put(_canon(BASE))
        self.assertTrue(self.detecta())

    def test_con_bom_tambien_se_detecta(self):
        self.put(_canon(BASE, bom=True))
        self.assertTrue(self.detecta())

    def test_otros_valores_no_se_marcan(self):
        for literal in ("400000", "1000000", '"500000"', "true", "null", "500000.0", "5e5", "[500000]"):
            with self.subTest(valor=literal):
                self.put('{"autoCompactWindow": %s, "model": "x"}' % literal)
                self.assertFalse(self.detecta())

    def test_fuera_de_la_raiz_o_en_otro_archivo_no_se_marca(self):
        self.put(json.dumps({"modelSettings": {"claude-x": {"autoCompactWindow": 500000}}}))
        self.assertFalse(self.detecta(), "solo dentro de modelSettings")
        self.put(json.dumps({"model": "x"}))
        self.put(_canon(BASE), os.path.join(self.claude, "settings.local.json"))
        self.assertFalse(self.detecta(), "settings.local.json no se mira")

    def test_archivo_ausente_o_que_no_parsea_no_se_marca_ni_falla(self):
        self.assertFalse(self.detecta(), "sin settings.json")
        for nombre, raw in (("no es json", b"{no es json"), ("raiz lista", b'[{"autoCompactWindow": 500000}]'),
                            ("no es utf-8", b'{"autoCompactWindow": 500000, "x": "\xff\xfe"}'), ("vacio", b"")):
            with self.subTest(caso=nombre):
                self.put(raw)
                self.assertFalse(self.detecta())
                pendientes = {r["id"]: r for r in nm.status(self.home)["guiados"]["pendientes"]}
                self.assertNotIn(KEY_ID, pendientes, "ni pendiente ni fila con error")

    def test_mira_el_dir_de_configuracion_en_uso(self):
        otro = os.path.join(self.home, "cfg")
        os.makedirs(otro)
        self.put(_canon(BASE))                                           # ~/.claude/settings.json la trae
        self.put(json.dumps({"model": "x"}), os.path.join(otro, "settings.json"))
        os.environ["CLAUDE_CONFIG_DIR"] = otro
        self.assertFalse(self.detecta(), "con CLAUDE_CONFIG_DIR no se mira ~/.claude")
        self.put(_canon(BASE), os.path.join(otro, "settings.json"))
        self.assertTrue(self.detecta())


class TestAplicar(Base):

    def run_step(self, allow_dev=True, config_dir=None):
        return _guided.run(self.ctx(config_dir), _step(), allow_dev=allow_dev)

    def test_critico_sin_la_respuesta_del_dev_no_corre(self):
        self.put(_canon(BASE))
        r = self.run_step(allow_dev=False)
        self.assertEqual(r["estado"], "pendiente", r)
        self.assertEqual(self.raw(), _canon(BASE))

    def test_critico_quita_solo_esa_llave_y_deja_el_resto_byte_a_byte(self):
        for nombre, kw in (("lf", {}), ("bom", {"bom": True}), ("crlf", {"nl": "\r\n"}), ("tab", {"indent": "\t"})):
            with self.subTest(forma=nombre):
                self.put(_canon(BASE, **kw))
                r = self.run_step()
                self.assertEqual(r["estado"], "aplicado", r)
                self.assertIsNone(r["respaldo"])
                self.assertEqual(self.raw(), _canon(self.sin_llave(), **kw))
                self.assertEqual(self.sobrantes(), [])
                self.assertNotIn(CENTINELA, json.dumps(r, ensure_ascii=False))
                self.assertFalse(_step().detectar(self.ctx()), "la segunda corrida no lo marca")
                self.assertEqual(self.run_step()["estado"], "sin-cambio")

    def test_archivo_que_no_viene_en_forma_de_dumps_queda_igual_en_contenido(self):
        self.put('{"a":[1,2],"autoCompactWindow":500000,"b":{"c":null}}')
        self.assertEqual(self.run_step()["estado"], "aplicado")
        self.assertEqual(json.loads(self.raw()), {"a": [1, 2], "b": {"c": None}})

    def test_llave_que_cambio_tras_la_deteccion_no_se_reescribe(self):
        # Forma que update_json no produce: si reescribiera el archivo (aunque sin cambios), los bytes cambiarían.
        for nombre, raw in (("otro valor", b'{"autoCompactWindow":400000,"a":[1,2]}'),
                            ("sin la llave", b'{"a":[1,2]}'),
                            ("pasa a modelSettings", b'{"modelSettings":{"m":{"autoCompactWindow":500000}}}')):
            with self.subTest(caso=nombre):
                self.put(raw)
                r = _step().aplicar(self.ctx())                          # como si la detección ya hubiera pasado
                self.assertEqual(r["estado"], "sin-cambio", r)
                self.assertEqual(self.raw(), raw)
                self.assertEqual(self.sobrantes(), [])

    def test_sin_archivo_o_ilegible_al_aplicar(self):
        r = _step().aplicar(self.ctx())
        self.assertEqual(r["estado"], "sin-cambio", r)
        self.put(b"{no es json")
        r = _step().aplicar(self.ctx())
        self.assertEqual(r["estado"], "fallo", r)
        self.assertEqual(self.raw(), b"{no es json")
        self.assertEqual(self.sobrantes(), [])

    def test_error_inyectado_al_reemplazar_deja_el_original(self):
        self.put(_canon(BASE))
        with mock.patch("os.replace", side_effect=PermissionError(13, "denegado")):
            r = self.run_step()
        self.assertEqual(r["estado"], "fallo", r)
        self.assertNotIn(CENTINELA, r["detalle"])
        self.assertEqual(self.raw(), _canon(BASE))
        self.assertEqual(self.sobrantes(), [])
        self.assertTrue(_step().detectar(self.ctx()), "sigue pendiente")

    @unittest.skipUnless(os.name == "nt", "solo en Windows el solo-lectura impide reemplazar y borrar")
    def test_settings_de_solo_lectura_falla_sin_dejar_temporal(self):
        self.put(_canon(BASE))
        os.chmod(self.settings, stat.S_IREAD)
        self.addCleanup(os.chmod, self.settings, stat.S_IWRITE)
        r = self.run_step()
        self.assertEqual(r["estado"], "fallo", r)
        self.assertNotIn(CENTINELA, r["detalle"])
        self.assertEqual(self.raw(), _canon(BASE))
        self.assertEqual(self.sobrantes(), [], "ni el temporal con la copia del settings")
        self.assertFalse(os.access(self.settings, os.W_OK), "sigue de solo lectura")
        self.assertTrue(_step().detectar(self.ctx()), "sigue pendiente")

    def test_variantes_de_alias_del_dir_de_configuracion(self):
        # Archivo del dev: por otra grafía se trata como la misma ruta; a través de un enlace se escribe en el
        # destino y el enlace queda intacto.
        for variante, tipo, ruta in alias_variants(self, self.claude):
            with self.subTest(variante=variante):
                self.put(_canon(BASE))
                self.assertTrue(_step().detectar(self.ctx(ruta)))
                r = self.run_step(config_dir=ruta)
                self.assertEqual(r["estado"], "aplicado", r)
                self.assertEqual(self.raw(), _canon(self.sin_llave()))
                self.assertEqual(self.sobrantes(), [])
                if tipo == ENLACE:
                    self.assertTrue(_machine.is_link(ruta), "el enlace sigue siendo enlace")

    def test_settings_enlazado_se_escribe_en_su_destino(self):
        destino = os.path.join(self.home, "dotfiles", "settings.json")
        os.makedirs(os.path.dirname(destino))
        self.put(_canon(BASE), destino)
        try:
            os.symlink(destino, self.settings)
        except (OSError, NotImplementedError):
            self.skipTest("sin permiso para enlaces simbólicos")
        r = self.run_step()
        self.assertEqual(r["estado"], "aplicado", r)
        self.assertTrue(os.path.islink(self.settings), "el enlace sigue siendo enlace")
        self.assertEqual(self.raw(destino), _canon(self.sin_llave()))
        self.assertEqual(self.sobrantes(os.path.dirname(destino)), [])


class TestPuntaAPunta(Base):

    def setUp(self):
        super().setUp()
        with contextlib.redirect_stderr(io.StringIO()):
            _db_shared._connect(self.db, SCHEMA).close()                 # `skip` se niega sin base
        p = mock.patch.object(nm, "_requisitos", lambda **kw: None)      # sin depender del Python de la suite
        p.start()
        self.addCleanup(p.stop)
        self.put(_canon(BASE))

    def call(self, fn, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            rc = fn(self.home, *args)
        return rc, out.getvalue()

    def pendientes(self):
        g = nm.status(self.home)["guiados"]
        return {r["id"]: r["clase"] for r in g["pendientes"] if not r["omitido"]}, {r["id"] for r in g["omitidos"]}

    def test_critico_guiados_y_al_iniciar_no_lo_corren_y_queda_en_el_menu(self):
        self.assertEqual(self.pendientes()[0].get(KEY_ID), "dev")
        _rc, out = self.call(nm.apply, (), False, True)                  # apply --guiados, sin --include
        g = json.loads(out)["guiados"]
        self.assertNotIn(KEY_ID, {r["id"] for r in g["aplicados"]})
        self.assertEqual(self.raw(), _canon(BASE))
        rc, text = self.call(nm.al_iniciar)
        self.assertEqual(rc, 0)
        self.assertEqual(self.raw(), _canon(BASE), "al iniciar sesión no se toca el settings")
        self.assertIn("`%s`" % KEY_ID, text, "va en el encargo del menú")
        self.assertNotIn(CENTINELA, text + out)

    def test_critico_include_lo_aplica(self):
        _rc, out = self.call(nm.apply, (KEY_ID,), False, True)           # apply --include
        g = json.loads(out)["guiados"]
        self.assertIn(KEY_ID, {r["id"] for r in g["aplicados"]}, out)
        self.assertEqual(self.raw(), _canon(self.sin_llave()))
        self.assertNotIn(CENTINELA, out)
        self.assertNotIn(KEY_ID, self.pendientes()[0])
        self.assertEqual(self.sobrantes(), [])

    def test_skip_lo_saca_de_lo_pendiente_sin_tocar_el_settings(self):
        self.assertIn(KEY_ID, self.pendientes()[0], "antes del «no» está pendiente")
        self.call(nm.skip, KEY_ID)
        pend, omitidos = self.pendientes()
        self.assertNotIn(KEY_ID, pend)
        self.assertIn(KEY_ID, omitidos)
        self.assertEqual(self.raw(), _canon(BASE))


if __name__ == "__main__":
    unittest.main()
