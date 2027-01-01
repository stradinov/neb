#!/usr/bin/env python3
"""test_bootstrap_context.py — el arranque en partes (bootstrap/neb-bootstrap-context.py, PD-742).

La plataforma topa cada salida de hook en 10,000 caracteres (supuesto R1); el arranque sale en partes de
LIMIT unidades UTF-16 o menos, una por entrada de hooks/hooks.json:
  • split_parts: sin pérdida, cada parte con su cabecera dentro de LIMIT, sin cortar un bloque de código,
    corte duro de una línea larga, caracteres fuera del BMP, desbordamiento con lugar para el aviso
  • el script como lo corre el hook: --part k reconstruye la salida completa con la misma huella y sin CR;
    parte fuera de rango, `neb: skip`, la subsesión interna y la compactación de un subagente no emiten nada; un CLAUDE.md que no está en UTF-8
    (8.11.0); el aviso va en la última
  • --check-size (gate 6 del pre-push): pasa sobre el repo y falla con un núcleo inflado, en partes o en caracteres
  • main() dentro del proceso, con un stdout sin `.buffer`
  • la oferta de actualización automática (hooks/lib/autoupdate.py): desde un caché simulado, sin decidir
    avisa en la parte 1 y no escribe; decidido sale igual que fuera del caché; el tope del aviso; con los
    cuatro avisos el arranque cabe
  • la base sin mudar (8.0.0: la de 7.x sigue en ~/.claude/neb.db y la carpeta de datos no tiene una usable):
    las partes no la miran ni abren ninguna base; `neb-migrate.py al-iniciar` la muda (8.0.0:mover-base) y deja
    la base testigo; el aviso de base de al-iniciar (_db_notice) la nombra sin crear nada, y calla con la
    testigo o con la base ya mudada; _readonly_db mira la carpeta de datos
  • el bloque del modo de operación del individuo (8.41.0): sección `operation` de config.json, validada;
    lo no reconocido sale en «Sin aplicar»; va después del bloque de idioma y no rompe el arranque

Framework: unittest (stdlib). Árboles, workspaces y HOME/USERPROFILE temporales, sin NEB_DATA (_entorno); nunca
toca ~/.claude ni ~/.neb reales.
  py -m unittest discover -s hooks/tests -p test_bootstrap_context.py
"""
import importlib.util
import io
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sin_registro  # noqa: E402,F401 — sin el registro real de Windows
import _entorno  # noqa: E402,F401 — quita NEB_DATA: la carpeta de datos es la del home temporal
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
NEB = os.path.abspath(os.path.join(HERE, "..", ".."))
SCRIPT = os.path.join(NEB, "bootstrap", "neb-bootstrap-context.py")

_spec = importlib.util.spec_from_file_location("neb_bootstrap_context", SCRIPT)
nb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nb)

HEADER_RE = re.compile(r"^# Arranque de Neb — parte (\d+) de (\d+) · huella ([0-9a-f]{8})\n\n")
CLEAN = ("NEB_HOME", "CLAUDE_PLUGIN_ROOT", "NEB_WORKSPACE", "NEB_HOOKS", "NEB_PROJECT_HOOKS",
         "NEB_INTERNAL_SUBSESSION", "CLAUDE_PREPROCESS_RECURSION", "CLAUDE_PROJECT_DIR",
         "CLAUDE_CODE_PLUGIN_CACHE_DIR")


def _tmp_home(test):
    """HOME y USERPROFILE temporales (en Windows expanduser lee USERPROFILE): el aviso de base sin mudar
    no depende de la máquina."""
    home = tempfile.mkdtemp(prefix="neb-test-home-")
    test.addCleanup(shutil.rmtree, home, True)
    return {"HOME": home, "USERPROFILE": home}


def u16(s):
    return len(s.encode("utf-16-le")) // 2


def seccion(titulo, subsecciones, largo):
    parrafo = ("Relleno con acentos: canción, año, pingüino. " * (largo // 40 + 1))[:largo]
    return "# %s\n\n" % titulo + "".join("## Sub %d\n\n%s\n\n" % (i, parrafo) for i in range(subsecciones))


class TestSplit(unittest.TestCase):

    def assertPartes(self, text, parts, rest=""):
        self.assertEqual("".join(parts) + rest, text)
        header = u16(nb.HEADER % (99, 99, "f" * 8))
        for p in parts:
            self.assertLessEqual(header + u16(p), nb.LIMIT)

    def test_sin_perdida_y_dentro_del_limite(self):
        text = "".join(seccion("S%d" % i, 5, 1500) for i in range(6))
        parts, rest = nb.split_parts(text)
        self.assertEqual(rest, "")
        self.assertGreater(len(parts), 1)
        self.assertPartes(text, parts)

    def test_corta_en_secciones_cuando_caben(self):
        text = "".join(seccion("S%d" % i, 2, 1500) for i in range(8))
        parts, _ = nb.split_parts(text)
        for p in parts:
            self.assertTrue(p.startswith("# S"), p[:20])

    def test_no_corta_dentro_de_un_bloque_de_codigo(self):
        codigo = "```bash\n" + "".join("# comentario %d\necho %d\n" % (i, i) for i in range(120)) + "```\n"
        text = seccion("A", 3, 2000) + codigo + "\n" + seccion("B", 3, 2000)
        start = text.index("```bash")
        end = text.index("```\n", start + 3) + 4
        parts, _ = nb.split_parts(text)
        self.assertPartes(text, parts)
        pos = 0
        for p in parts[:-1]:
            pos += len(p)
            self.assertFalse(start < pos < end, "corte dentro del bloque de código en %d" % pos)

    def test_corte_duro_de_una_linea_larga(self):
        text = "# Larga\n\n" + "a" * 25000 + "\n"
        parts, _ = nb.split_parts(text)
        self.assertGreaterEqual(len(parts), 3)
        self.assertPartes(text, parts)

    def test_fuera_del_bmp_cuenta_doble(self):
        text = "# Emoji\n\n" + "\U0001F6A8" * 6000 + "\n"
        self.assertEqual(u16("\U0001F6A8"), 2)
        parts, _ = nb.split_parts(text)
        self.assertGreaterEqual(len(parts), 2)
        self.assertPartes(text, parts)

    def test_desbordamiento_deja_lugar_al_aviso(self):
        text = "".join("# S%d\n\n%s\n\n" % (i, "x" * 8000) for i in range(15))
        parts, rest = nb.split_parts(text)
        self.assertEqual(len(parts), nb.MAX_PARTS)
        self.assertTrue(rest)
        self.assertPartes(text, parts, rest)
        self.assertLessEqual(u16(parts[-1]), nb._body_budget() - nb.NOTICE_RESERVE)


class TestPartesDelArranque(unittest.TestCase):
    """El script como lo corre cada entrada de hooks/hooks.json."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="neb-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home_env = _tmp_home(self)

    def _run(self, *args, entrada=b"", **env):
        e = {k: v for k, v in os.environ.items() if k not in CLEAN}
        e["NEB_HOME"] = NEB
        e.update(self.home_env)
        e.update(env)
        r = subprocess.run([sys.executable, SCRIPT] + [str(a) for a in args], env=e, input=entrada,
                           capture_output=True, timeout=60)
        return r.returncode, r.stdout.decode("utf-8"), r.stderr.decode("utf-8")

    def _out(self, *args, **env):
        rc, out, err = self._run(*args, **env)
        self.assertEqual(rc, 0, err)
        return out

    def _partes(self, **env):
        return [self._out("--part", k, **env) for k in range(1, nb.MAX_PARTS + 1)]

    def _evento(self, **campos):
        return json.dumps(dict({"session_id": "s", "cwd": self.tmp, "hook_event_name": "SessionStart",
                                "source": "compact"}, **campos)).encode("utf-8")

    def test_critico_la_compactacion_de_un_subagente_no_recibe_el_arranque(self):
        for tipo in ("general-purpose", "neb:code-reviewer", ""):
            for parte in (1, 2):
                with self.subTest(tipo=tipo, parte=parte):
                    entrada = self._evento(agent_id="a1", agent_type=tipo)
                    self.assertEqual(self._run("--part", parte, entrada=entrada), (0, "", ""))
        self.assertEqual(self._run("--part", 1, entrada=self._evento(agent_id="a1")), (0, "", ""))

    def test_las_demas_entradas_reciben_el_arranque(self):
        # Guarda de regresión: ninguna de estas es la compactación de un subagente que nació sin arranque.
        completo = self._out("--part", 1)
        self.assertIsNotNone(HEADER_RE.match(completo))
        for nombre, entrada in (("compacta el hilo principal", self._evento()),
                                ("hilo principal abierto con --agent", self._evento(agent_type="general-purpose")),
                                ("agent_id nulo", self._evento(agent_id=None)),
                                ("compacta un fork", self._evento(agent_id="a1", agent_type="fork")),
                                ("agent_id en otro origen", self._evento(source="startup", agent_id="a1")),
                                ("JSON ilegible", b"no es json"), ("JSON que no es objeto", b'["lista"]'),
                                ("bytes que no son UTF-8", b"\xff\xfe{")):
            with self.subTest(nombre):
                self.assertEqual(self._out("--part", 1, entrada=entrada), completo)

    def test_sin_parte_no_lee_stdin(self):
        # La salida completa es para diagnóstico: corrida a mano, un stdin abierto no la deja esperando.
        r, w = os.pipe()
        self.addCleanup(os.close, w)
        self.addCleanup(os.close, r)
        e = {k: v for k, v in os.environ.items() if k not in CLEAN}
        e.update(self.home_env, NEB_HOME=NEB)
        p = subprocess.run([sys.executable, SCRIPT], env=e, stdin=r, capture_output=True, timeout=60)
        self.assertIn("# Arranque", p.stdout.decode("utf-8"))

    def test_las_partes_reconstruyen_el_arranque(self):
        full = self._out()
        outs = self._partes()
        llenas = [o for o in outs if o]
        self.assertTrue(all(outs[:len(llenas)]), "las partes con contenido van primero")
        self.assertGreater(len(llenas), 1)
        cuerpos, n, huellas = [], set(), set()
        for k, o in enumerate(llenas, 1):
            m = HEADER_RE.match(o)
            self.assertIsNotNone(m, o[:80])
            self.assertEqual(int(m.group(1)), k)
            n.add(int(m.group(2)))
            huellas.add(m.group(3))
            self.assertNotIn("\r", o)
            self.assertLessEqual(u16(o), nb.LIMIT)
            cuerpos.append(o[m.end():])
        self.assertEqual(n, {len(llenas)})
        self.assertEqual(huellas, {nb.fingerprint(full)})
        self.assertEqual("".join(cuerpos), full)

    def test_parte_fuera_de_rango_no_emite(self):
        for arg in (nb.MAX_PARTS + 1, 0, "x"):
            self.assertEqual(self._out("--part", arg), "")

    def test_neb_skip_y_subsesion_no_emiten(self):
        with open(os.path.join(self.tmp, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write("# Proyecto\n\n<!-- neb: skip -->\n")
        self.assertEqual(self._partes(CLAUDE_PROJECT_DIR=self.tmp), [""] * nb.MAX_PARTS)
        self.assertEqual(self._out("--part", 1, NEB_INTERNAL_SUBSESSION="1"), "")

    def test_claude_md_que_no_esta_en_utf8(self):
        # 8.11.0: un CLAUDE.md en cp1252 se lee con reemplazo. Con el marcador no emite nada; sin él, la parte 1 sale
        # normal. Antes, el UnicodeDecodeError tumbaba el arranque.
        claude_md = os.path.join(self.tmp, "CLAUDE.md")
        with open(claude_md, "wb") as f:
            f.write("# Configuración\n\n<!-- neb: skip -->\n".encode("cp1252"))
        self.assertEqual(self._run("--part", 1, CLAUDE_PROJECT_DIR=self.tmp), (0, "", ""))
        with open(claude_md, "wb") as f:
            f.write("# Configuración\n".encode("cp1252"))
        rc, out, err = self._run("--part", 1, CLAUDE_PROJECT_DIR=self.tmp)
        self.assertEqual((rc, err), (0, ""))
        self.assertTrue(out.startswith("# Arranque de Neb — parte 1 de "), out[:200])

    def test_desbordamiento_avisa_en_la_ultima(self):
        ov = os.path.join(self.tmp, "ws", "ov")
        os.makedirs(os.path.join(ov, "overlays"))
        open(os.path.join(ov, "overlays", "detect-profile.local.sh"), "w").close()
        with open(os.path.join(ov, "startup.md"), "w", encoding="utf-8") as f:
            f.write("".join("# Extensión %d\n\n%s\n\n" % (i, "y" * 8000) for i in range(15)))
        ws = os.path.join(self.tmp, "ws")
        ultima = self._out("--part", nb.MAX_PARTS, NEB_WORKSPACE=ws)
        self.assertIn("**Aviso de Neb (entorno):** el arranque no cupo en %d partes" % nb.MAX_PARTS, ultima)
        self.assertIn("overlay del adoptante", ultima)
        self.assertLessEqual(u16(ultima), nb.LIMIT)
        self.assertEqual(self._out("--part", nb.MAX_PARTS + 1, NEB_WORKSPACE=ws), "")

    def test_check_size_pasa_sobre_el_repo(self):
        rc, out, err = self._run("--check-size", "--root", NEB)
        self.assertEqual(rc, 0, err)
        self.assertIn("arranque del núcleo", out)

    def test_check_size_falla_con_un_nucleo_inflado(self):
        os.makedirs(os.path.join(self.tmp, "general"))
        with open(os.path.join(self.tmp, "general", "startup.md"), "w", encoding="utf-8") as f:
            f.write("# Arranque\n\n" + "".join(seccion("S%d" % i, 4, 2000) for i in range(10)))
        rc, _, err = self._run("--check-size", "--root", self.tmp)
        self.assertEqual(rc, 1)
        self.assertIn("tope %d de %d" % (nb.NUCLEUS_MAX_PARTS, nb.MAX_PARTS), err)

    def _nucleo(self, secciones):
        os.makedirs(os.path.join(self.tmp, "general"), exist_ok=True)
        with open(os.path.join(self.tmp, "general", "startup.md"), "w", encoding="utf-8") as f:
            f.write("# Arranque\n\n" + "".join(seccion("S%d" % i, 4, 2000) for i in range(secciones)))
        return self._run("--check-size", "--root", self.tmp)

    def test_check_size_falla_por_caracteres_aunque_quepa_en_partes(self):
        # Cada seccion mide ~8,100 caracteres y cabe en una parte.
        justo_arriba = nb.NUCLEUS_MAX_CHARS // 8100 + 1
        rc, _, err = self._nucleo(justo_arriba)
        self.assertEqual(rc, 1)
        self.assertIn("(tope %d)" % nb.NUCLEUS_MAX_CHARS, err)
        partes = int(re.search(r"; (\d+) partes", err).group(1))
        self.assertLessEqual(partes, nb.NUCLEUS_MAX_PARTS)
        rc, _, err = self._nucleo(justo_arriba - 2)
        self.assertEqual(rc, 0, err)

    def test_check_size_la_raiz_larga_solo_pesa_en_la_intro(self):
        # 50 enlaces: si salieran absolutos, la raíz simulada sumaría 50 * LONG_ROOT caracteres.
        os.makedirs(os.path.join(self.tmp, "general"))
        with open(os.path.join(self.tmp, "general", "startup.md"), "w", encoding="utf-8") as f:
            f.write("# Arranque\n\n" + "".join("[d%d](../process/d%d.md)\n" % (i, i) for i in range(50)))
        rc, out, err = self._run("--check-size", "--root", self.tmp)
        self.assertEqual(rc, 0, err)
        chars = int(re.search(r": (\d+) caracteres", out).group(1))
        self.assertGreater(chars, 2 * nb.LONG_ROOT)       # la intro lleva la raíz simulada (dos veces)
        self.assertLess(chars, 50 * nb.LONG_ROOT)

    def test_check_size_sin_raiz_falla(self):
        rc, _, err = self._run("--check-size")
        self.assertEqual(rc, 1)
        self.assertIn("uso:", err)


class TestMainEnProceso(unittest.TestCase):
    """test_subsession.py llama a main() con un io.StringIO, que no tiene `.buffer`."""

    def setUp(self):
        patcher = mock.patch.dict(os.environ, _tmp_home(self))
        patcher.start()
        self.addCleanup(patcher.stop)
        self._saved = {k: os.environ.get(k) for k in CLEAN}
        for k in CLEAN:
            os.environ.pop(k, None)
        os.environ["NEB_HOME"] = NEB

    def tearDown(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _main(self, argv=None):
        buf, old = io.StringIO(), sys.stdout
        sys.stdout = buf
        try:
            with mock.patch.object(sys, "stdin", io.StringIO("")):  # con --part, main lee stdin: no el de quien corre la suite
                nb.main(argv)
        finally:
            sys.stdout = old
        return buf.getvalue()

    def test_sin_argumentos_y_con_parte(self):
        self.assertIn("Arranque de Neb (inyectado por el plugin)", self._main())
        self.assertIsNotNone(HEADER_RE.match(self._main(["--part", "1"])))

    def test_sin_stdin_o_desde_una_terminal_sale_el_arranque(self):
        # Guarda de regresión: pythonw deja sys.stdin en None, y una terminal nunca manda el fin de la entrada.
        terminal = mock.Mock(**{"isatty.return_value": True, "buffer.read.return_value": b""})
        for stdin in (None, terminal):
            with self.subTest(stdin=stdin), mock.patch.object(sys, "stdin", stdin):
                self.assertFalse(nb._subagent_compaction())
        terminal.buffer.read.assert_not_called()


class TestAvisoActualizacion(unittest.TestCase):
    """La oferta de actualización automática: el script corre desde un caché de plugins simulado, que es
    de donde saca el marketplace y el dir de configuración (hooks/lib/autoupdate.py). Nunca toca ~/.claude."""

    AVISO = "la actualización automática del plugin de Neb no está decidida (marketplace `neb`)"

    def setUp(self):
        self.cfg = tempfile.mkdtemp(prefix="neb-test-cfg-")
        self.addCleanup(shutil.rmtree, self.cfg, True)
        self.root = os.path.join(self.cfg, "plugins", "cache", "neb", "neb", "9.9.9")
        skip = shutil.ignore_patterns("tests", "__pycache__")
        for d in ("bootstrap", "hooks"):
            shutil.copytree(os.path.join(NEB, d), os.path.join(self.root, d), ignore=skip)
        self.script = os.path.join(self.root, "bootstrap", "neb-bootstrap-context.py")
        self.helper = os.path.join(self.root, "hooks", "lib", "autoupdate.py")
        self.home_env = _tmp_home(self)

    def _config(self, settings=None, known=None):
        for path, value in ((os.path.join(self.cfg, "settings.json"), settings),
                            (os.path.join(self.cfg, "plugins", "known_marketplaces.json"), known)):
            entry = {"source": {"source": "github", "repo": "acme/neb"}}
            if value is not None:
                entry["autoUpdate"] = value
            data = {"neb": entry} if path.endswith("known_marketplaces.json") else {"extraKnownMarketplaces": {"neb": entry}}
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f)

    def _snapshot(self):
        out = {}
        for base, _, files in os.walk(self.cfg):
            for name in files:
                p = os.path.join(base, name)
                with open(p, "rb") as f:
                    out[os.path.relpath(p, self.cfg)] = f.read()
        return out

    def _out(self, *args, script=None, **env):
        e = {k: v for k, v in os.environ.items() if k not in CLEAN}
        e["NEB_HOME"] = NEB
        e["PYTHONDONTWRITEBYTECODE"] = "1"
        e["CLAUDE_CONFIG_DIR"] = self.cfg       # el dir de configuración en uso es el de la prueba
        e.update(self.home_env)
        e.update(env)
        r = subprocess.run([sys.executable, script or self.script] + [str(a) for a in args], env=e,
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8"))
        return r.stdout.decode("utf-8")

    def _partes(self, **env):
        outs = [self._out("--part", k, **env) for k in range(1, nb.MAX_PARTS + 1)]
        llenas = [o for o in outs if o]
        heads = [HEADER_RE.match(o) for o in llenas]
        self.assertTrue(all(heads))
        self.assertEqual(len({m.group(3) for m in heads}), 1, "todas las partes llevan la misma huella")
        self.assertEqual({int(m.group(2)) for m in heads}, {len(llenas)})
        for o in llenas:
            self.assertLessEqual(u16(o), nb.LIMIT)
            self.assertNotIn("el arranque no cupo", o)
        return llenas

    def test_sin_decidir_avisa_en_la_parte_1_y_no_escribe(self):
        self._config()
        antes = self._snapshot()
        partes = self._partes()
        self.assertIn("**Aviso de Neb (entorno):** " + self.AVISO, partes[0])
        # La forma con la ruta del ayudante, si cabe en el tope; si no (dir temporal largo), la que no la trae.
        larga = "corre con Python `%s` con `enable`" % self.helper.replace("\\", "/")
        corta = "corre con Python `hooks/lib/autoupdate.py` del plugin con `enable`"
        cabe = u16(nb.ENV_NOTICE % (nb.AUTOUPDATE_NOTICE % ("neb", larga))) <= 800
        self.assertIn(larga if cabe else corta, partes[0])
        self.assertEqual(sum(self.AVISO in p for p in partes), 1)
        self.assertEqual(self._snapshot(), antes)

    def test_sin_la_entrada_en_el_settings_no_avisa(self):
        # Ahí `enable` y `disable` rechazan: una oferta que no se puede contestar volvería en cada sesión.
        self._config()
        settings = os.path.join(self.cfg, "settings.json")
        with open(settings, "w", encoding="utf-8") as f:
            json.dump({"env": {}, "extraKnownMarketplaces": {"otro": {}}}, f)
        self.assertNotIn(self.AVISO, self._out())
        os.remove(settings)
        self.assertNotIn(self.AVISO, self._out())

    def test_cache_fuera_del_dir_de_configuracion_no_avisa(self):
        # El settings solo se deduce de la ruta si el caché cuelga del dir de configuración en uso
        # (CLAUDE_CODE_PLUGIN_CACHE_DIR fija otra raíz, y puede no estar en el entorno del proceso).
        self._config()
        self.assertIn(self.AVISO, self._out())
        otro = tempfile.mkdtemp(prefix="neb-test-otro-")
        self.addCleanup(shutil.rmtree, otro, True)
        self.assertNotIn(self.AVISO, self._out(CLAUDE_CONFIG_DIR=otro))
        self.assertNotIn(self.AVISO, self._out(CLAUDE_CONFIG_DIR=otro,
                                               CLAUDE_CODE_PLUGIN_CACHE_DIR=os.path.join(self.cfg, "plugins")))

    def test_decidido_sale_igual_que_fuera_del_cache(self):
        fuera = self._out(script=SCRIPT)
        self.assertNotIn(self.AVISO, fuera)
        for settings, known in ((True, None), (False, None), (None, True), (None, False), (False, True)):
            self._config(settings, known)
            self.assertEqual(self._out(), fuera, (settings, known))

    def test_archivo_ilegible_o_marketplace_desconocido_no_avisa(self):
        self._config()
        with open(os.path.join(self.cfg, "settings.json"), "w", encoding="utf-8") as f:
            f.write("{ roto")
        self.assertNotIn(self.AVISO, self._out())
        os.remove(os.path.join(self.cfg, "settings.json"))
        os.remove(os.path.join(self.cfg, "plugins", "known_marketplaces.json"))
        self.assertNotIn(self.AVISO, self._out())

    def test_sin_el_modulo_no_avisa(self):
        self._config()
        os.remove(self.helper)
        out = self._out()
        self.assertNotIn(self.AVISO, out)
        self.assertIn("Arranque de Neb (inyectado por el plugin)", out)

    def test_con_los_cuatro_avisos_cabe(self):
        self._config()
        viejo = os.path.join(self.cfg, "plugins", "cache", "neb", "neb", "6.0.0")
        partes = self._partes(NEB_HOME=viejo, CLAUDE_PLUGIN_ROOT=NEB, NEB_HOOKS="usage-tracker,Notify")
        self.assertLessEqual(len(partes), nb.MAX_PARTS)
        todo = "".join(partes)
        for texto in ("`NEB_HOME` apunta al cache del plugin", "retirados que siguen activados",
                      "no reconoce", self.AVISO):
            self.assertIn(texto, todo)
        self.assertEqual(todo.count("**Aviso de Neb (entorno):**"), 4)

    def test_tope_del_aviso(self):
        self.assertEqual(nb.AUTOUPDATE_NOTICE_MAX, 800)
        for marketplace in ("neb", "m" * 40):
            for largo in (10, 60, 100, 140, 400):
                bootstrap_dir = os.path.join(os.sep + "x" * largo, "bootstrap")
                with mock.patch.object(nb, "pending_offer", return_value=marketplace):
                    aviso = nb._autoupdate_offer(bootstrap_dir)
                self.assertIsNotNone(aviso, (marketplace, largo))
                self.assertLessEqual(u16(nb.ENV_NOTICE % aviso), nb.AUTOUPDATE_NOTICE_MAX, (marketplace, largo))
                self.assertIn("`%s`" % marketplace, aviso)
                self.assertNotIn("\\", aviso)
                if largo >= 140:
                    self.assertIn("`hooks/lib/autoupdate.py` del plugin", aviso)
                elif largo <= 60 and marketplace == "neb":
                    self.assertIn("x/hooks/lib/autoupdate.py` con `enable`", aviso)

    def test_fuera_del_cache_no_hay_oferta(self):
        if "plugins" in NEB and "cache" in NEB:
            self.skipTest("el repo vive dentro de un caché de plugins")
        self.assertIsNone(nb._autoupdate_offer(os.path.join(NEB, "bootstrap")))


class TestAvisoBaseSinMudar(unittest.TestCase):
    """La base de 7.x que sigue en ~/.claude/neb.db (8.0.0): las partes del arranque no la miran ni la avisan (desde
    7.5.0 no abren ninguna base), no crean la nueva; la entrada de migración de SessionStart (`neb-migrate.py
    al-iniciar`) corre 8.0.0:mover-base, que deja respaldo y la base testigo, y lo reporta. Mientras no se mude,
    su aviso de base (_db_notice) la nombra."""

    AVISO = "migración guiada de Neb"

    def setUp(self):
        self.home_env = _tmp_home(self)
        self.home = self.home_env["HOME"]
        self.base = os.path.join(self.home, ".claude")
        os.makedirs(self.base)
        self.legacy = os.path.join(self.base, "neb.db")
        self.target = os.path.join(self.home, ".neb", "neb.db")

    def _base(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        con = sqlite3.connect(path)
        con.execute("CREATE TABLE work (id INTEGER PRIMARY KEY)")
        con.commit()
        con.close()

    def _env(self):
        e = {k: v for k, v in os.environ.items() if k not in CLEAN}
        e["NEB_HOME"] = NEB
        e.update(self.home_env)
        return e

    def _out(self):
        r = subprocess.run([sys.executable, SCRIPT], env=self._env(), capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8"))
        return r.stdout.decode("utf-8")

    def _carpeta(self):
        return sorted(os.listdir(self.base))

    def test_critico_las_partes_no_miran_la_base_vieja(self):
        self._base(self.legacy)
        st = os.stat(self.legacy)
        out = self._out()
        self.assertNotIn(self.AVISO, out)
        self.assertNotIn("/neb:migrate", out)
        self.assertNotIn("La base de Neb sigue en", out)
        self.assertEqual(self._carpeta(), ["neb.db"])
        self.assertFalse(os.path.exists(self.target))
        st2 = os.stat(self.legacy)
        self.assertEqual((st.st_size, st.st_mtime_ns), (st2.st_size, st2.st_mtime_ns))

    def test_critico_al_iniciar_muda_la_base_vieja_y_deja_la_testigo(self):
        self._base(self.legacy)
        r = subprocess.run([sys.executable, os.path.join(NEB, "bootstrap", "neb-migrate.py"), "al-iniciar"],
                           env=self._env(), capture_output=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8"))
        out = r.stdout.decode("utf-8")
        self.assertIn("`8.0.0:mover-base`", out)
        self.assertIn("aplicó al iniciar la sesión", out)
        self.assertNotIn("sesión nueva", out)
        self.assertNotIn("La base de Neb sigue en", out)
        self.assertTrue(os.path.isfile(self.target))
        sys.path.insert(0, os.path.join(NEB, "hooks", "lib"))
        import _relocate
        self.assertTrue(_relocate.is_witness(self.legacy))
        con = sqlite3.connect(self.target)
        try:
            self.assertIsNotNone(con.execute("SELECT 1 FROM sqlite_master WHERE name = 'work'").fetchone())
        finally:
            con.close()

    def test_sin_la_base_vieja_no_avisa(self):
        self._base(self.target)
        self.assertNotIn("8.0.0:mover-base", self._out())

    def test_critico_env_notices_no_abre_ninguna_base(self):
        real = sqlite3.connect
        self._base(self.legacy)
        for nueva in (False, True):
            with self.subTest(nueva=nueva):
                if nueva:
                    self._base(self.target)
                abiertos = []

                def espia(path, *a, **k):
                    abiertos.append(str(path))
                    return real(path, *a, **k)
                with mock.patch.dict(os.environ, self.home_env), mock.patch("sqlite3.connect", espia):
                    notices = nb._env_notices(os.path.join(NEB, "bootstrap"))
                self.assertFalse(abiertos, "las partes no abren ninguna base (7.5.0)")
                self.assertFalse(any(self.AVISO in n for n in notices), notices)

    def test_base_vieja_vacia_no_avisa(self):
        open(self.legacy, "wb").close()
        with mock.patch.dict(os.environ, self.home_env):
            notices = nb._env_notices(os.path.join(NEB, "bootstrap"))
        self.assertFalse(any("8.0.0" in n for n in notices), notices)
        self.assertIsNone(nb._db_notice(os.path.join(NEB, "bootstrap"), NEB, home=self.home))

    def test_critico_db_notice_nombra_la_base_sin_mudar_sin_crear_nada(self):
        self._base(self.legacy)
        st = os.stat(self.legacy)
        with mock.patch.dict(os.environ, self.home_env):
            text = nb._db_notice(os.path.join(NEB, "bootstrap"), NEB, home=self.home)
        self.assertIsNotNone(text)
        self.assertTrue(text.startswith("La base de Neb sigue en " + self.legacy), text)
        self.assertIn("Avísale al dev", text)
        self.assertIn("/neb:migrate", text)
        self.assertIn("8.0.0:mover-base", text)
        self.assertTrue(text.endswith("."), text)
        self.assertLessEqual(u16(nb.ENV_NOTICE % text), nb.DB_NOTICE_MAX)
        self.assertFalse(os.path.exists(os.path.dirname(self.target)), "no crea la carpeta de datos")
        self.assertEqual(self._carpeta(), ["neb.db"])
        st2 = os.stat(self.legacy)
        self.assertEqual((st.st_size, st.st_mtime_ns), (st2.st_size, st2.st_mtime_ns))

    def test_db_notice_calla_con_la_testigo_y_con_la_base_mudada(self):
        sys.path.insert(0, os.path.join(NEB, "hooks", "lib"))
        import _relocate
        _relocate.write_witness(self.legacy, "8.0.0")
        bootstrap = os.path.join(NEB, "bootstrap")
        with mock.patch.dict(os.environ, self.home_env):
            self.assertIsNone(nb._db_notice(bootstrap, NEB, home=self.home))
            self._base(self.target)
            self.assertIsNone(nb._db_notice(bootstrap, NEB, home=self.home))

    def test_readonly_db_mira_la_carpeta_de_datos(self):
        mig = nb._load_module(os.path.join(NEB, "hooks", "lib", "_migrations.py"), "neb_migrations_prueba")
        self._base(self.legacy)
        self.assertIsNone(nb._readonly_db(mig, self.home))
        self._base(self.target)
        self.assertEqual(nb._readonly_db(mig, self.home), self.target)


class TestAvisoSonido(unittest.TestCase):
    """Los hooks notify-on-* activados que no suenan como se configuraron se avisan en el arranque (7.2.0).
    El aviso solo lee: no genera la caché de `chimes-loud`."""

    AVISO = "Hooks de sonido que no suenan como se configuraron"

    def setUp(self):
        self.home_env = _tmp_home(self)
        self.claude = os.path.join(self.home_env["HOME"], ".claude")
        os.makedirs(self.claude)
        self.falta = os.path.join(self.home_env["HOME"], "falta.wav")

    def _cfg(self, hook, data):
        """Sección notify.<stop|permission> de <home>/.neb/config.json (8.0.0); la del otro hook se conserva."""
        data_dir = os.path.join(self.home_env["HOME"], ".neb")
        os.makedirs(data_dir, exist_ok=True)
        path = os.path.join(data_dir, "config.json")
        cfg = {"schema": 1, "notify": {}}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                cfg = json.load(f)
        cfg["notify"][hook.replace("notify-on-", "")] = data
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f)

    def _cfg_suelto(self, hook, data):
        """JSON suelto de 7.x en <home>/.claude: solo cuenta sin config.json (residuo que sale en 9.0.0)."""
        with open(os.path.join(self.claude, "%s.json" % hook), "w", encoding="utf-8") as f:
            json.dump(data, f)

    def _notices(self, hooks="notify-on-stop,notify-on-permission", extra=None):
        env = dict(self.home_env, NEB_HOOKS=hooks)
        env.update(extra or {})
        with mock.patch.dict(os.environ, env):
            for k in ("NEB_PROJECT_HOOKS",):
                os.environ.pop(k, None)
            return [n for n in nb._env_notices(os.path.join(NEB, "bootstrap")) if self.AVISO in n]

    def _player_path(self):
        """PATH con un reproductor falso, para que en POSIX el aviso no salga por falta de reproductor."""
        if os.name == "nt":
            return {}
        bindir = tempfile.mkdtemp(prefix="neb-test-bin-")
        self.addCleanup(shutil.rmtree, bindir, True)
        exe = os.path.join(bindir, "aplay")
        with open(exe, "w") as f:
            f.write("#!/bin/sh\n")
        os.chmod(exe, 0o755)
        return {"PATH": bindir}

    def test_critico_ruta_inexistente_avisa_y_config_valida_no(self):
        extra = self._player_path()
        self._cfg("notify-on-stop", {"wav": self.falta})
        notices = self._notices(extra=extra)
        self.assertEqual(len(notices), 1, notices)
        self.assertIn("`notify-on-stop` usa el sonido por defecto: no existe %s" % self.falta, notices[0])
        self.assertNotIn("`notify-on-permission`", notices[0])
        self._cfg("notify-on-stop", {"wav": None})
        self.assertEqual(self._notices(extra=extra), [])

    def test_critico_enabled_false_o_hook_no_activado_no_avisan(self):
        extra = self._player_path()
        self._cfg("notify-on-stop", {"enabled": False, "wav": self.falta})
        self.assertEqual(self._notices(extra=extra), [])
        self._cfg("notify-on-stop", {"wav": self.falta})
        self.assertEqual(self._notices(hooks="logbook-sync", extra=extra), [])
        self.assertEqual(self._notices(hooks="", extra=extra), [])

    def test_critico_chimes_loud_no_escribe_en_el_arranque(self):
        self._cfg("notify-on-stop", {"wav": "chimes-loud"})
        self._notices(extra=self._player_path())
        self.assertFalse(os.path.exists(os.path.join(self.claude, "neb-sounds")))
        self.assertFalse(os.path.exists(os.path.join(self.home_env["HOME"], ".neb", "cache")))

    def test_sin_config_json_avisa_desde_el_suelto_de_7x(self):
        extra = self._player_path()
        self._cfg_suelto("notify-on-stop", {"wav": self.falta})
        notices = self._notices(extra=extra)
        self.assertEqual(len(notices), 1, notices)
        self.assertIn("no existe %s" % self.falta, notices[0])

    @unittest.skipIf(os.name == "nt", "en Windows el reproductor lo da el sistema")
    def test_sin_reproductor_avisa(self):
        empty = tempfile.mkdtemp(prefix="neb-test-bin-")
        self.addCleanup(shutil.rmtree, empty, True)
        notices = self._notices(hooks="notify-on-permission", extra={"PATH": empty})
        self.assertEqual(len(notices), 1, notices)
        self.assertIn("`notify-on-permission` no suena: no hay reproductor", notices[0])


class TestBloqueIdioma(unittest.TestCase):
    """La sección `language` de <datos>/config.json llega como bloque de idioma del individuo, después de la
    configuración personal (8.0.0). Solo las perillas declaradas; `base` solo si no es `es`."""

    TITULO = "# Idioma del individuo (config.json, inyectado por el plugin)"
    PERSONAL = "# Configuracion personal (inyectada por el plugin)"

    def setUp(self):
        self.home_env = _tmp_home(self)
        self.home = self.home_env["HOME"]
        self.ws = tempfile.mkdtemp(prefix="neb-test-ws-")
        self.addCleanup(shutil.rmtree, self.ws, True)
        os.makedirs(os.path.join(self.ws, "personal"))
        with open(os.path.join(self.ws, "personal", "dev.md"), "w", encoding="utf-8") as f:
            f.write("# Personal de prueba\n\nvariedad: espana (en prosa)\n")

    def _config(self, language, raw=None):
        data_dir = os.path.join(self.home, ".neb")
        os.makedirs(data_dir, exist_ok=True)
        with open(os.path.join(data_dir, "config.json"), "w", encoding="utf-8") as f:
            f.write(raw if raw is not None else json.dumps({"schema": 1, "language": language}))

    def _full(self):
        e = {k: v for k, v in os.environ.items() if k not in CLEAN}
        e.update(self.home_env, NEB_HOME=NEB, NEB_WORKSPACE=self.ws, CLAUDE_PLUGIN_OPTION_USERNAME="dev")
        e.pop("NEB_DATA", None)
        r = subprocess.run([sys.executable, SCRIPT], env=e, capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        return r.stdout.decode("utf-8")

    def test_critico_perillas_declaradas_despues_de_la_configuracion_personal(self):
        self._config({"variedad": "mexico", "tratamiento": "usted", "registro": None, "base": "es"})
        out = self._full()
        self.assertIn(self.TITULO, out)
        self.assertGreater(out.index(self.TITULO), out.index(self.PERSONAL))
        bloque = out[out.index(self.TITULO):]
        self.assertIn('- `variedad`: `"mexico"`', bloque)
        self.assertIn('- `tratamiento`: `"usted"`', bloque)
        self.assertNotIn("`registro`", bloque)
        self.assertNotIn("`base`", bloque)
        self.assertNotIn("Hoy solo `es`", bloque)

    def test_critico_sin_perillas_declaradas_no_hay_bloque(self):
        for caso in ("sin config", {"base": "es"}, {"variedad": None}):
            with self.subTest(caso=caso):
                if caso != "sin config":
                    self._config(caso)
                self.assertNotIn(self.TITULO, self._full())

    def test_config_ilegible_no_rompe_el_arranque_ni_emite_el_bloque(self):
        self._config(None, raw="{roto")
        out = self._full()
        self.assertIn(self.PERSONAL, out)
        self.assertNotIn(self.TITULO, out)

    def test_base_distinta_de_es_avisa_sin_lineamientos(self):
        self._config({"base": "en"})
        bloque = self._full().split(self.TITULO, 1)[1]
        self.assertIn('- `base`: `"en"`', bloque)
        self.assertIn("Hoy solo `es` tiene lineamientos", bloque)

    def test_valor_con_comillas_invertidas_y_salto_no_rompe_el_formato(self):
        self._config({"variedad": "mx`\n# Inyectado" + "x" * 80})
        bloque = self._full().split(self.TITULO, 1)[1]
        linea = [l for l in bloque.splitlines() if l.startswith("- `variedad`")][0]
        self.assertNotIn("\n# Inyectado", bloque)
        self.assertTrue(linea.endswith("…`"), linea)
        self.assertEqual(linea.count("`"), 4)


class TestBloqueOperacion(unittest.TestCase):
    """La sección `operation` de <datos>/config.json llega como bloque del modo de operación del individuo,
    después del bloque de idioma (8.41.0). Valida los valores: lo que no reconoce sale en «Sin aplicar»."""

    TITULO = "# Modo de operación del individuo (config.json, inyectado por el plugin)"
    IDIOMA = TestBloqueIdioma.TITULO
    PERSONAL = TestBloqueIdioma.PERSONAL
    SIN_APLICAR = ("**Sin aplicar** (no reconocido: en `mode` rige `normal`; en una clave, en `custom`, `ask`; "
                   "en `max_child_sessions`, 3): ")

    def setUp(self):
        self.home_env = _tmp_home(self)
        self.home = self.home_env["HOME"]
        self.ws = tempfile.mkdtemp(prefix="neb-test-ws-")
        self.addCleanup(shutil.rmtree, self.ws, True)
        os.makedirs(os.path.join(self.ws, "personal"))
        with open(os.path.join(self.ws, "personal", "dev.md"), "w", encoding="utf-8") as f:
            f.write("# Personal de prueba\n")

    def _config(self, operation, **otras):
        self._crudo(json.dumps(dict({"schema": 1, "operation": operation}, **otras)))

    def _crudo(self, texto, encoding="utf-8"):
        data_dir = os.path.join(self.home, ".neb")
        os.makedirs(data_dir, exist_ok=True)
        with open(os.path.join(data_dir, "config.json"), "w", encoding=encoding) as f:
            f.write(texto)

    def _full(self):
        e = {k: v for k, v in os.environ.items() if k not in CLEAN}
        e.update(self.home_env, NEB_HOME=NEB, NEB_WORKSPACE=self.ws, CLAUDE_PLUGIN_OPTION_USERNAME="dev")
        e.pop("NEB_DATA", None)
        r = subprocess.run([sys.executable, SCRIPT], env=e, capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        return r.stdout.decode("utf-8")

    def _bloque(self):
        out = self._full()
        self.assertIn(self.TITULO, out)
        return out.split(self.TITULO, 1)[1]

    def _en_proceso(self):
        with mock.patch.dict(os.environ, self.home_env):
            return nb._operation_block(os.path.dirname(SCRIPT))

    def test_critico_sin_nada_declarado_no_hay_bloque(self):
        vacia = {"mode": None, "max_child_sessions": 3,
                 "approvals": {k: None for k in ("clarification", "replanning", "confirmation", "integration",
                                                 "delivery", "destructive", "third_parties", "closure",
                                                 "child_session")}}
        for caso in ("sin config", {}, vacia, None, {"approvals": None}, {"approvals": {}}):
            with self.subTest(caso=caso):
                if caso != "sin config":
                    self._config(caso)
                out = self._full()
                self.assertIn(self.PERSONAL, out)
                self.assertNotIn(self.TITULO, out)

    def test_critico_sale_con_un_solo_campo_declarado(self):
        for operation, linea in (({"mode": "unattended"}, "- `mode`: `unattended`"),
                                 ({"mode": "normal"}, "- `mode`: `normal`"),
                                 ({"approvals": {"delivery": "ask"}}, "- `approvals.delivery`: `ask`"),
                                 ({"approvals": {"child_session": "covered"}},
                                  "- `approvals.child_session`: `covered`"),
                                 ({"max_child_sessions": 0}, "- `max_child_sessions`: `0`")):
            with self.subTest(operation=operation):
                self._config(operation)
                bloque = self._bloque()
                self.assertEqual([l for l in bloque.splitlines() if l.startswith("- `")], [linea])
                self.assertIn("Antes de tu siguiente acción en un requerimiento, lee `general/operation-modes.md`",
                              bloque)
                self.assertIn("salvo lo que el overlay fija en `ask`", bloque)
                self.assertNotIn("Sin aplicar", bloque)

    def test_critico_cada_campo_invalido_solo_sale_en_sin_aplicar(self):
        for operation, aviso in (({"mode": "x"}, '`mode` = `"x"`'),
                                 ({"mode": "desatendido"}, '`mode` = `"desatendido"`'),
                                 ({"mode": 5}, "`mode` = `5`"),
                                 ({"max_child_sessions": -1}, "`max_child_sessions` = `-1`"),
                                 ({"max_child_sessions": 2.5}, "`max_child_sessions` = `2.5`"),
                                 ({"max_child_sessions": True}, "`max_child_sessions` = `true`"),
                                 ({"max_child_sessions": "3"}, '`max_child_sessions` = `"3"`'),
                                 ({"max_child_sessions": None}, "`max_child_sessions` = `null`"),
                                 ({"max_child_sessions": 10 ** 70},
                                  "`max_child_sessions` = `1" + "0" * 63 + "…`"),
                                 ({"approvals": "x"}, '`approvals` = `"x"`'),
                                 ({"approvals": {"delivery": "si"}}, '`approvals.delivery` = `"si"`'),
                                 ({"approvals": {"delivery": True}}, "`approvals.delivery` = `true`"),
                                 ({"approvals": {"production": "ask"}}, "`approvals.production`"),
                                 ({"approvals": {"": "ask"}}, "`approvals.(vacía)`"),
                                 ({"": 1}, "`(vacía)`"),
                                 ({"hijas": "unattended"}, "`hijas`")):
            with self.subTest(operation=operation):
                self._config(operation)
                bloque = self._bloque()
                self.assertIn(self.SIN_APLICAR + aviso + ". Avisa al dev.", bloque)
                self.assertIn("no declara nada que se aplique", bloque)
                self.assertEqual([l for l in bloque.splitlines() if l.startswith("- `")], [])

    def test_critico_seccion_de_otro_tipo_avisa_y_no_rompe_el_arranque(self):
        for raw, aviso in (("x", '`operation` = `"x"`'), ([1], "`operation` = `[1]`"), (3, "`operation` = `3`")):
            with self.subTest(raw=raw):
                self._config(raw)
                out = self._full()
                self.assertIn(self.PERSONAL, out)
                self.assertIn(self.TITULO, out)
                self.assertIn(self.SIN_APLICAR + aviso + ".", out.split(self.TITULO, 1)[1])

    def test_valido_e_invalido_juntos(self):
        self._config({"mode": "custom", "approvals": {"delivery": "ask", "closure": "si", "production": "ask"},
                      "max_child_sessions": 3, "extra": 1})
        bloque = self._bloque()
        self.assertEqual([l for l in bloque.splitlines() if l.startswith("- `")],
                         ["- `mode`: `custom`", "- `approvals.delivery`: `ask`"])
        self.assertIn(self.SIN_APLICAR + '`approvals.closure` = `"si"`; `approvals.production`; `extra`. ', bloque)

    def test_orden_idioma_y_despues_modo(self):
        self._config({"mode": "unattended"}, language={"variedad": "mexico"})
        out = self._full()
        self.assertLess(out.index(self.PERSONAL), out.index(self.IDIOMA))
        self.assertLess(out.index(self.IDIOMA), out.index(self.TITULO))

    def test_tope_de_llaves_sin_aplicar(self):
        self._config({"k%02d" % i: 1 for i in range(13)})
        bloque = self._bloque()
        self.assertIn("`k09`; y 3 más. Avisa al dev.", bloque)
        self.assertNotIn("`k10`", bloque)

    def test_valor_y_llave_hostiles_no_rompen_el_formato(self):
        hostil = "x`\n# Inyectado é" + "y" * 80
        self._config({"mode": hostil, hostil: 1})
        bloque = self._bloque()
        self.assertNotIn("\n# Inyectado", bloque)
        lineas = [l for l in bloque.splitlines() if l.startswith("**Sin aplicar**")]
        self.assertEqual(len(lineas), 1, bloque)
        linea = lineas[0]
        avisos = linea.split("): ", 1)[1]
        self.assertEqual(avisos.count("`"), 6, linea)
        self.assertNotIn("é", avisos)
        self.assertIn("…`", linea)

    def test_critico_config_ilegible_avisa_y_no_calla(self):
        aviso = "no es un objeto JSON legible: su sección `operation` no se leyó. En el nivel del individuo rige `normal`"
        for texto in ('{"schema": 1, "operation": {"mode": "normal"},}', "[1]", '"x"', "{"):
            with self.subTest(texto=texto):
                self._crudo(texto)
                out = self._full()
                self.assertIn(self.PERSONAL, out)
                self.assertIn(self.TITULO, out)
                bloque = out.split(self.TITULO, 1)[1]
                self.assertIn(aviso, bloque)
                self.assertIn(".neb/config.json` no es", bloque)
                self.assertIn("Avisa al dev.", bloque)
                self.assertNotIn("- `", bloque)
        # UTF-16 con BOM, como lo escribe `Out-File` de Windows PowerShell 5.1: ni siquiera se lee como texto
        self._crudo('{"schema": 1, "operation": {"mode": "unattended"}}', encoding="utf-16")
        out = self._full()
        self.assertIn(self.TITULO, out)
        bloque = out.split(self.TITULO, 1)[1]
        self.assertIn(aviso, bloque)
        self.assertNotIn("- `", bloque)
        for texto in ("", "  \n", "{}"):
            with self.subTest(sin_aviso=texto):
                self._crudo(texto)
                self.assertNotIn(self.TITULO, self._full())

    def test_critico_approvals_sin_efecto_fuera_de_custom(self):
        sin_efecto = "**Sin efecto**: rige `mode` = `%s` (las llaves `approvals` rigen solo en `custom`; aquí todas valen `%s`%s): %s. Avisa al dev."
        fijo = ", salvo lo que el overlay fija en `ask`"   # solo donde el modo las cubre
        for mode, approvals, esperado in (
                ("unattended", {"delivery": "ask", "closure": "covered", "confirmation": "ask"},
                 sin_efecto % ("unattended", "covered", fijo, "`approvals.confirmation`; `approvals.delivery`")),
                ("normal", {"delivery": "covered", "closure": "ask"},
                 sin_efecto % ("normal", "ask", "", "`approvals.delivery`")),
                # modo no reconocido: en este nivel rige `normal`, y la clave que difiere se avisa
                ("unatended", {"delivery": "covered", "closure": "ask"},
                 sin_efecto % ("normal", "ask", "", "`approvals.delivery`")),
                (5, {"delivery": "covered"}, sin_efecto % ("normal", "ask", "", "`approvals.delivery`")),
                ("custom", {"delivery": "ask", "closure": "covered"}, None),
                ("unattended", {"delivery": "covered"}, None),
                ("normal", {"delivery": "ask"}, None),
                (None, {"delivery": "ask", "closure": "covered"}, None)):
            with self.subTest(mode=mode, approvals=approvals):
                self._config({"mode": mode, "approvals": approvals})
                bloque = self._bloque()
                for key, value in approvals.items():
                    self.assertIn("- `approvals.%s`: `%s`" % (key, value), bloque)
                if esperado:
                    self.assertIn(esperado, bloque)
                else:
                    self.assertNotIn("Sin efecto", bloque)

    def test_blocks_pasa_la_etiqueta_y_la_ruta_del_bloque(self):
        self._config({"mode": "unattended"})
        with mock.patch.dict(os.environ, self.home_env):
            for k in CLEAN + ("NEB_DATA",):
                os.environ.pop(k, None)
            operation = nb._operation_block(os.path.dirname(SCRIPT))
            bloques = nb._blocks(nb._load_assembler(os.path.dirname(SCRIPT)), NEB, os.path.dirname(SCRIPT))
        self.assertIsNotNone(operation)
        where, text = operation
        self.assertEqual(bloques[-1], ("modo de operación del individuo", where, text))
        self.assertTrue(where.endswith(".neb/config.json"), where)

    def test_la_fuente_del_bloque_es_la_ruta_de_config_json(self):
        self._config({"mode": "unattended"})
        bloque = self._en_proceso()
        self.assertIsNotNone(bloque)
        where, text = bloque
        self.assertIsInstance(where, str, "el bloque sale sin ruta fuente")
        self.assertTrue(where.endswith(".neb/config.json"), where)
        self.assertIn("`%s`" % where, text)
        aviso = nb._overflow_notice([("modo de operación del individuo", where, text)], 0, "resto")
        self.assertIn("modo de operación del individuo (`%s`)" % where, aviso)

    def test_una_excepcion_dentro_del_bloque_no_sale_y_se_avisa(self):
        self._config({"mode": "unattended", "hijas": 1})
        sano = self._en_proceso()
        self.assertIsNotNone(sano)
        self.assertNotIn("no se leyó", sano[1])
        self.assertIn("Declarado en", sano[1])
        # con la ruta ya resuelta, el aviso la nombra; sin ella, nombra `config.json`
        for roto, fuente in (("_operation_shown", sano[0]), ("_load_module", "config.json")):
            with mock.patch.object(nb, roto, side_effect=RuntimeError("roto")):
                bloque = self._en_proceso()
            self.assertIsNotNone(bloque, roto)
            where, text = bloque
            self.assertEqual(where, fuente, roto)
            self.assertIn("# Modo de operación del individuo", text, roto)
            self.assertIn("La sección `operation` de `%s` no se leyó" % fuente, text, roto)
            self.assertIn("rige `normal`", text, roto)
            self.assertIn("Avisa al dev.", text, roto)
            self.assertNotIn("Declarado en", text, roto)

    def test_modos_y_valores_son_los_de_la_sede(self):
        with open(os.path.join(NEB, "general", "operation-modes.md"), encoding="utf-8") as f:
            sede = f.read()
        self.assertIn("\n## Los tres modos\n", sede)
        tabla = sede.split("\n## Los tres modos\n", 1)[1].split("\n## ", 1)[0]
        filas = [l for l in tabla.splitlines() if l.startswith("| ") and not l.startswith("| Modo |")]
        modos = [m.group(1) for m in (re.match(r"\| [^|]+\| `([a-z]+)` \|", l) for l in filas) if m]
        self.assertEqual(len(modos), len(filas), filas)
        self.assertEqual(tuple(modos), nb.OPERATION_MODES)
        valores = re.search(r"\*\*Valores de una clave\.\*\* `([a-z]+)` o `([a-z]+)`\.", sede)
        self.assertIsNotNone(valores, "la sede ya no dice «Valores de una clave» con dos valores")
        self.assertEqual(valores.groups(), nb.OPERATION_APPROVALS)


if __name__ == "__main__":
    unittest.main()
