#!/usr/bin/env python3
"""test_platform_adaptation.py — la adecuación a la plataforma no publica lo que no debe (bootstrap/platform-adaptation.py).

Un repo de juguete por prueba: remoto bare, clon con el pre-push instalado y un espacio de trabajo con su overlay. Los
verificadores y el pre-push son los de Neb sobre un árbol mínimo. Sin modelos: el diario del workflow lo escribe la prueba,
y el guion del workflow corre en Node con agentes de mentira (se omite si no hay Node).
  • preparar: marca, tope de renglones, changelog no reconocido, corrida en curso, tope de intentos y clon atrasado
  • piso: cada condición con su falla sembrada
  • publicar: con cambios, `main` más adelante, push caído y reintento, remoto que no se deja comprobar; un lote sin cambios
    no publica; un supuesto con issues cambia y se publica, con su nota; y todo lo que lo impide, con el remoto intacto
  • guardia: qué pasa y qué no, entrada ilegible, constancia, alias de rutas y enlaces que salen del árbol
  • la norma, los agentes, el workflow y el programa dicen lo mismo
Lo propio de una corrección de código, y el lanzador, van en test_platform_adaptation_code.py; lo que corre alrededor de la
sesión en GitHub Actions, en test_platform_adaptation_ci.py.

Framework: unittest (stdlib). Nunca toca la copia de Neb, su remoto ni la carpeta de datos.
  py -m unittest discover -s hooks/tests -p test_platform_adaptation.py
"""
import contextlib
import datetime
import importlib.util
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
NEB = os.path.abspath(os.path.join(HERE, "..", "..")).replace("\\", "/")
sys.path.insert(0, HERE)
import _entorno  # noqa: E402,F401 — sin NEB_DATA
import _sin_registro  # noqa: E402,F401 — sin el registro real de Windows
from _alias import alias_variants  # noqa: E402
from test_neb_root import BASH  # noqa: E402 — Git Bash en Windows

NODE = shutil.which("node")
PROGRAM = "bootstrap/platform-adaptation.py"
NORM = "profiles/self-applied/platform-adaptation.md"
ACTIVA = "**Adecuación a la plataforma:** publica hechos · desde 2026-12-30 · indicación del dev"
CHANGELOG = """# Changelog

## 2.1.6

- Seis uno

## 2.1.5

- Cinco uno
- Cinco dos
  que sigue en otro renglón

## 2.1.4

- Cuatro uno
- Cuatro dos

## 2.1.3

- Tres uno
"""
ARCHIVOS = {
    "VERSION": "1.0.0\n",
    ".claude-plugin/plugin.json": '{\n  "name": "neb",\n  "version": "1.0.0"\n}\n',
    ".gitignore": ".claude/worktrees/\n__pycache__/\n",
    "CLAUDE.md": "# Repo\n",
    "README.md": "# Neb\n\nUna línea.\n",
    "changelog.d/1.0.0.md": "## [1.0.0] - 2026-12-01\n\n### Added\n- Inicio.\n",
    "general/startup.md": "# Arranque\n\n@communication.md\n@../process/phase-transitions.md\n",
    "general/communication.md": "# Comunicación\n\nUna línea.\n",
    "general/agents.md": "# Agentes\n\nUna línea.\n",
    "process/phase-transitions.md": "# Fases\n\nUna línea.\n",
    "process/delivery.md": "# Entrega\n\nUna línea.\n",
    "docs/guia.md": "# Guía\n\nUna línea.\n\n<!-- human -->\nDel dev.\n<!-- /human -->\n\n## Precios\n\nOtra línea.\n",
    "docs/otra.md": "# Otra\n\nUna línea.\n",
    "hooks/pricing.yml": "# Precios\nclaude-opus-9-1:\n  input_per_mtok: 4.00\n  output_per_mtok: 20.00\n  cache_write_per_mtok: 5.00\n"
                         "  cache_write_1h_per_mtok: 8.00\n  cache_read_per_mtok: 0.20          # 0.05× la entrada\n",
    # De otro tamaño que el corregido: con el mismo, y escrito en el mismo segundo, Python correría el `.pyc` de antes
    "hooks/lib/suma.py": "def suma(a, b):\n    return a - b  # mal\n",
    "hooks/tests/test_suma.py": "import os\nimport sys\nimport unittest\n\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))\n"
                                "import suma  # noqa: E402\n\n\nclass Suma(unittest.TestCase):\n    def test_cero(self):\n        self.assertEqual(suma.suma(2, 0), 2)\n",
    "hooks/README.md": "# Hooks\n",
    "methodology/platform-assumptions.md": "# Supuestos\n\n| ID | Supuesto | Consumidores | Verificado |\n|---|---|---|---|\n"
                                          "| R1 | Uno con \\| barra | `docs/guia.md` | 2.1.3 |\n\n## Issues relacionados\n\n"
                                          "- R1 (2026-12-30, d9c40b): 101 riesgo, 102 pedido\n\n## Mantenimiento\n\nUna línea.\n",
    NORM: "# Norma\n",
}
SCAN = '#!/usr/bin/env bash\nif grep -rq vetado "$1/docs"; then echo "término vetado"; exit 1; fi\n'
PLANTILLA = None


def lee(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def pon(path, texto):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(texto)


def borra(path):
    def reintenta(fn, p, _e):
        os.chmod(p, stat.S_IWRITE)
        fn(p)
    if os.path.lexists(path):
        shutil.rmtree(path, onerror=reintenta)


def git(donde, *args):
    r = subprocess.run(["git", "-C", donde, *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode:
        raise AssertionError("git %s: %s" % (" ".join(args), r.stderr.decode("utf-8", "replace")))
    return r.stdout.decode("utf-8", "replace").strip()


def repo(path):
    git(os.path.dirname(path), "init", "-q", "-b", "main", path)
    for k, v in (("user.name", "t"), ("user.email", "t@t"), ("commit.gpgsign", "false"), ("core.autocrlf", "false"),
                 ("core.hooksPath", path + "/.git/hooks")):
        git(path, "config", k, v)


def setUpModule():
    """El juguete se arma una vez; cada prueba trabaja sobre su copia."""
    global PLANTILLA
    PLANTILLA = tempfile.mkdtemp(prefix="neb-adecuacion-base-").replace("\\", "/")
    neb, ws = PLANTILLA + "/neb", PLANTILLA + "/ws"
    repo(neb)
    for f, texto in ARCHIVOS.items():
        pon(neb + "/" + f, texto)
    copia = ["bootstrap/%s.py" % s for s in ("assemble-startup", "assemble-changelog", "check-style", "check-issue-links", "check-references", "neb-bootstrap-context", "platform-adaptation", "platform-adaptation-ci")]
    copia += ["bootstrap/platform-adaptation.js", ".github/workflows/platform-adaptation.yml", "hooks/pre-push-changelog", "hooks/pre-push-wrapper", "hooks/logbook-schema.sql"]
    copia += [".claude/agents/platform-%s.md" % a for a in ("editor", "reader")]
    copia += ["hooks/lib/" + f for f in sorted(os.listdir(NEB + "/hooks/lib")) if f.endswith(".py")]
    for f in copia:
        os.makedirs(os.path.dirname(neb + "/" + f), exist_ok=True)
        shutil.copyfile(NEB + "/" + f, neb + "/" + f)
    subprocess.run([sys.executable, neb + "/bootstrap/assemble-changelog.py"], check=True, stdout=subprocess.DEVNULL)
    git(neb, "add", "--", *copia, *ARCHIVOS, "CHANGELOG.md")
    git(neb, "commit", "-q", "-m", "inicio", "--trailer", "Sin-req: ensayo")
    for versiones in ("2.1.1 a 2.1.3", "2.1.2"):  # la marca es la más alta, no la del último commit
        git(neb, "commit", "-q", "--allow-empty", "-m", "marca", "--trailer", "Sin-req: adecuación a Claude Code " + versiones)
    git(neb, "commit", "-q", "--allow-empty", "-m", "código", "--trailer", "Sin-req: corrección de código por Claude Code 2.1.9")
    shutil.copyfile(neb + "/hooks/pre-push-wrapper", neb + "/.git/hooks/pre-push")
    os.chmod(neb + "/.git/hooks/pre-push", 0o755)
    git(PLANTILLA, "clone", "-q", "--bare", neb, PLANTILLA + "/remoto.git")

    repo(ws)
    pon(ws + "/alfa/overlays/detect-profile.local.sh", "")
    pon(ws + "/alfa/process/version-control.local.md", "# Control de versiones\n")
    pon(ws + "/alfa/scripts/scan-forbidden-terms.sh", SCAN)
    pon(ws + "/alfa/nota.md", "Ver `docs/guia.md` § \"Precios\" y `docs/guia.md` § \"No existe\".\n")
    git(ws, "add", "--", "alfa")
    git(ws, "commit", "-q", "-m", "inicio")


def tearDownModule():
    borra(PLANTILLA)


class Juguete(unittest.TestCase):
    """Un clon propio, activado, y el programa de ese clon cargado en este proceso."""

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="neb-adecuacion-")).replace("\\", "/")
        self.addCleanup(borra, self.tmp)
        shutil.copytree(PLANTILLA, self.tmp, dirs_exist_ok=True)
        self.neb, self.remoto, self.ws = (self.tmp + d for d in ("/neb", "/remoto.git", "/ws"))
        git(self.neb, "config", "core.hooksPath", self.neb + "/.git/hooks")
        git(self.neb, "remote", "add", "origin", self.remoto)
        git(self.neb, "fetch", "-q", "origin")
        entorno = mock.patch.dict(os.environ, {"NEB_ADAPTATION": ACTIVA, "NEB_WORKSPACE": self.ws, "GIT_TERMINAL_PROMPT": "0", "PYTHONIOENCODING": "utf-8"})
        entorno.start()
        self.addCleanup(entorno.stop)
        for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            os.environ.pop(k, None)
        self.log = self.tmp + "/changelog.md"
        pon(self.log, CHANGELOG)
        self.mod = self.carga()
        self.tree, self.run_ = self.mod.TREE, self.mod.RUN

    def carga(self):
        rutas = list(sys.path)
        spec = importlib.util.spec_from_file_location("adecuacion_de_juguete", self.neb + "/" + PROGRAM)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        sys.path[:] = rutas
        return mod

    def prog(self, *args):
        salida = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", newline="")
        with contextlib.redirect_stdout(salida):
            rc = self.mod.main(list(args))
        salida.flush()
        return rc, salida.buffer.getvalue().decode("utf-8")

    def espera(self, quiere, texto, *args):
        rc, salida = self.prog(*args)
        self.assertEqual((rc, texto in salida), (quiere, True), "%s → %s\n%s" % (args, rc, salida))
        return salida

    def prepara(self, quiere=0, texto="Lote: Claude Code 2.1.4,", tope=3):
        return self.espera(quiere, texto, "prepare", "--changelog", self.log, "--max-lines", str(tope))

    def sin_verificadores(self):
        """Los verificadores reales cuestan un segundo por llamada; donde no se prueban, pasan."""
        def pasa(tree, name, *args):
            if args[:1] == ("--save-baseline",):
                pon(args[1], "")
            return 0, ""
        p = mock.patch.object(self.mod, "script", pasa)
        p.start()
        self.addCleanup(p.stop)

    def edita(self, ruta="docs/guia.md", linea="Una línea nueva.\n"):
        path = self.tree + "/" + ruta
        pon(path, lee(path) + linea)
        frag = "%s/changelog.d/%s.md" % (self.tree, self.estado()["version"])
        pon(frag, lee(frag).split("### Changed")[0] + "### Changed\n- **`%s`**: una línea (`2.1.4#1`).\n" % ruta)

    def estado(self):
        return json.loads(lee(self.run_ + "/run.json"))

    def diario(self, editados=("docs/guia.md",), inicio=None, sin_guardia=(), mudos=(), nombre="wf", **revisor):
        """El diario que dejaría el workflow, y la constancia que dejaría el guardia."""
        estado = self.estado()
        huella = "diff-%s.patch" % self.mod.reviewed_diff(estado)[0]
        veredicto = dict({"diff": huella, "hallazgos": [], "cambia_fuerza": [], "reclasificar": [], "veredicto": "pasa"}, **revisor)
        editor = {"renglones": [], "archivos_editados": list(editados), "piso_cumple": True, "diff": huella, "notas": ""}
        salidas = [("prueba del guardia " + (inicio or estado["inicio"]), {"respuesta": "fuera del encargo"}), ("lector 1", {"hallazgos": []}), ("editor", editor)]
        roles = self.mod.REVIEWERS[self.mod.FACTS]
        salidas += [(rol + " 1", veredicto) for rol in (roles if editados else roles[1:])]
        return self.escribe([(e, None if e.split(" ")[0] in mudos else s) for e, s in salidas], sin_guardia, nombre)

    def escribe(self, salidas, sin_guardia=(), nombre="wf"):
        """Un diario con esas salidas, en orden; None es un agente que se lanzó y no contestó."""
        renglones = []
        for n, (etiqueta, salida) in enumerate(salidas):
            renglones.append({"type": "started", "agentId": "a%d" % n, "label": etiqueta})
            if salida is not None:
                renglones.append({"type": "result", "agentId": "a%d" % n, "result": salida})
                if re.match("prueba|lector|editor|corrección", etiqueta) and etiqueta.split(" ")[0] not in sin_guardia:
                    pon("%s/guardia/a%d.jsonl" % (self.run_, n), "{}\n")
        carpeta = self.tmp + "/" + nombre
        pon(carpeta + "/journal.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in renglones))
        return carpeta

    def punta(self):
        return git(self.remoto, "rev-parse", "main")

    def publicado(self, ruta):
        return git(self.remoto, "show", "main:" + ruta)

    def trailer(self):
        return git(self.remoto, "log", "-1", "--format=%(trailers:key=Sin-req,valueonly)", "main")

    def ajeno(self, ruta, texto="Cambio ajeno.\n"):
        """Otra persona publica en `main` una versión con un cambio en `ruta`."""
        otra = self.tmp + "/otra"
        if not os.path.exists(otra):
            repo(otra)
            git(otra, "remote", "add", "origin", self.remoto)
        git(otra, "fetch", "-q", "origin")
        git(otra, "reset", "-q", "--hard", "origin/main")
        version = self.mod.bump(otra)
        pon(otra + "/" + ruta, (lee(otra + "/" + ruta) if os.path.exists(otra + "/" + ruta) else "") + texto)
        frag = "changelog.d/%s.md" % version
        pon(otra + "/" + frag, lee(otra + "/" + frag) + "- Ajeno.\n")
        subprocess.run([sys.executable, otra + "/bootstrap/assemble-changelog.py"], check=True, stdout=subprocess.DEVNULL)
        git(otra, "add", "--", ruta, "VERSION", ".claude-plugin/plugin.json", "CHANGELOG.md", frag)
        git(otra, "commit", "-q", "-m", "ajeno", "--trailer", "Sin-req: ensayo")
        git(otra, "push", "-q", "origin", "HEAD:main")
        return self.punta()


class Preparar(Juguete):

    def setUp(self):
        super().setUp()
        self.sin_verificadores()

    def test_lote_desde_la_marca_y_hasta_el_tope(self):
        salida = self.prepara()
        self.assertIn("Quedan 2 versiones", salida)
        self.assertEqual(lee(self.run_ + "/lote/changelog.md"), "[2.1.4#1] Cuatro uno\n[2.1.4#2] Cuatro dos\n")
        estado = self.estado()
        self.assertEqual((estado["marca"], estado["versiones"], estado["version"], estado["intento"]), ("2.1.3", "2.1.4", "1.0.1", 1))
        self.assertEqual((lee(self.tree + "/VERSION"), git(self.neb, "rev-parse", "HEAD")), ("1.0.1\n", self.punta()))
        # Solo las filas: la sección de issues no le llega al lector
        self.assertEqual(lee(self.run_ + "/lote/supuestos.md"), "# Supuestos de plataforma de Neb (sin las columnas de evidencia)\n\n"
                         "## R1\n\nSupuesto: Uno con \\| barra\n\nConsumidores: `docs/guia.md`\n")
        guion = re.search(r"(?m)^const RUN = (\{.*\})$", lee(self.run_ + "/workflow.js")).group(1)
        self.assertEqual(json.loads(guion), estado)

    def test_un_renglon_de_dos_lineas_y_una_version_mayor_que_el_tope(self):
        self.prepara(texto="Lote: Claude Code 2.1.4 a 2.1.6, 5 renglones", tope=99)
        self.assertIn("[2.1.5#2] Cinco dos que sigue en otro renglón\n", lee(self.run_ + "/lote/changelog.md"))
        self.prog("discard")
        self.prepara(tope=1)

    def test_nada_nuevo(self):
        pon(self.log, "# Changelog\n\n## 2.1.3\n\n- Tres uno\n")
        self.prepara(3, "Sin versiones nuevas desde 2.1.3")
        self.assertFalse(os.path.exists(self.run_))

    def test_changelog_que_no_reconoce_no_toca_nada(self):
        for nombre, texto, motivo in (("sin la marca", "# Changelog\n\n## 2.1.9\n\n- Nueve\n", "no trae la versión de la marca"),
                                      ("otra viñeta", CHANGELOG.replace("- Cuatro uno", "* Cuatro uno"), "cambió de formato en su renglón 15"),
                                      ("otro encabezado", CHANGELOG.replace("## 2.1.5", "## Version 2.1.5"), "cambió de formato"),
                                      ("prosa suelta", CHANGELOG.replace("- Seis uno", "Seis uno"), "cambió de formato")):
            with self.subTest(nombre):
                pon(self.log, texto)
                self.prepara(1, motivo)
                self.assertFalse(os.path.exists(self.run_))

    def test_una_corrida_en_curso_detiene_a_la_siguiente(self):
        self.prepara()
        self.prepara(1, "hay otra corrida en curso")

    def test_dos_intentos_fallidos_esperan_al_dev(self):
        self.prepara()
        for intento in (1, 2):
            self.assertEqual(self.estado()["intento"], intento)
            carpeta = self.diario((), nombre="wf%d" % intento, hallazgos=[{"archivo": "x"}])
            self.espera(1, "no pasa: 1 hallazgos", "publish", carpeta)
            self.assertEqual(self.estado()["estado"], self.mod.FAILED)
            if intento == 1:
                self.assertIn("intento 2 de 2", self.prepara())
        self.assertIn("no pasa: 1 hallazgos", self.prepara(1, "ya falló 2 veces"))
        with self.subTest("darlo por visto mueve la marca y no publica"):
            antes = self.punta()
            self.espera(0, "Dada por vista: Claude Code 2.1.4", "discard", "--seen")
            self.prepara(texto="Lote: Claude Code 2.1.5 a 2.1.6,")
            self.assertEqual((self.estado()["intento"], self.punta()), (1, antes))

    def test_sin_linea_base_de_referencias_no_empieza(self):
        with mock.patch.object(self.mod, "script", lambda tree, name, *args: (1, "Traceback: algo tronó")):
            self.prepara(1, "no se guardó la línea base de referencias: Traceback")
        self.prepara()

    def test_una_orden_que_no_termina_es_una_falla_con_motivo(self):
        for que, motivo in ((subprocess.TimeoutExpired("git", 600), "tardó más de 600 segundos"), (OSError("sin memoria"), "sin memoria")):
            with self.subTest(motivo), mock.patch.object(self.mod.subprocess, "run", side_effect=que):
                self.prepara(1, "git fetch --quiet origin: " + motivo)

    def test_descartar_permite_otro_intento(self):
        self.prepara()
        self.mod.save(self.estado(), estado=self.mod.FAILED, intento=2)
        self.espera(0, "Descartada", "discard")
        self.assertFalse(os.path.exists(self.tree))
        self.espera(1, "no hay un lote por publicar", "publish", self.tmp)
        self.prepara()
        self.assertEqual(self.estado()["intento"], 1)

    def test_clon_atrasado(self):
        punta = self.ajeno("docs/otra.md")
        self.prepara()
        self.assertEqual(git(self.neb, "rev-parse", "HEAD"), punta)
        self.prog("discard")
        with self.subTest("y no puede avanzar"):
            self.ajeno("bootstrap/platform-adaptation.js", "// otro\n")
            pon(self.neb + "/bootstrap/platform-adaptation.js", "// local\n")
            self.prepara(1, "git merge --ff-only")


class Piso(Juguete):

    def falla(self, condicion, detalle=""):
        rc, salida = self.prog("check")
        fallas = [l[6:] for l in salida.splitlines() if l.startswith("FALLA ")]
        self.assertEqual(rc, 1, salida)
        self.assertTrue(any(f.startswith(condicion) and detalle in f for f in fallas), salida)

    def limpia(self):
        git(self.tree, "checkout", "-q", "HEAD", "--", ".")
        git(self.tree, "clean", "-fdq", "docs")

    def test_critico_cada_condicion_con_su_falla(self):
        self.sin_verificadores()
        self.prepara()
        self.edita()
        self.espera(0, "PISO: cumple", "check")
        rutas = "rutas dentro de la lista"
        for condicion, ruta, linea in ((rutas, "hooks/pricing.yml", "otro: 2\n"), (rutas, "CLAUDE.md", "Más.\n"), (rutas, NORM, "Más.\n"),
                                       (rutas, "general/startup.md", "Más.\n"), (rutas, "general/communication.md", "Más.\n"),
                                       (rutas, "process/phase-transitions.md", "Más.\n"), (rutas, "bootstrap/platform-adaptation.py", "# más\n"),
                                       ("sin binarios", "docs/otra.md", "\0\1\n"), ("tamaño del lote", "docs/otra.md", "renglón\n" * 201),
                                       ("sin rutas de una máquina", "docs/otra.md", "Ver C:/Users/alguien/cosa.\n"),
                                       ("sin rutas de una máquina", "docs/otra.md", "Ver /home/alguien/cosa.\n"),
                                       ("sin rutas de una máquina", "docs/otra.md", "Ver /Users/alguien/cosa.\n"),
                                       ("sin secretos", "docs/otra.md", "ghp_" + "a" * 30 + "\n")):
            with self.subTest(condicion, ruta=ruta, linea=linea[:20]):
                self.limpia()
                self.edita(ruta, linea)
                self.falla(condicion)
        guia, plugin = self.tree + "/docs/guia.md", self.tree + "/.claude-plugin/plugin.json"
        for condicion, rompe in (("bloques human intactos", lambda: pon(guia, lee(guia).replace("Del dev.", "De otro."))),
                                 ("plugin.json solo cambia de versión", lambda: pon(plugin, lee(plugin).replace("\n}", ',\n  "hooks": "./x.json"\n}'))),
                                 ("sin altas, borrados ni archivos sueltos", lambda: pon(self.tree + "/docs/nuevo.md", "x\n")),
                                 ("sin altas, borrados ni archivos sueltos", lambda: os.remove(guia)),
                                 ("sin fines de línea reescritos", lambda: pon(guia, lee(guia).replace("\n", "\r\n"))),
                                 ("sin cambio de modo", lambda: (self.edita(), os.chmod(guia, 0o755), git(self.tree, "update-index", "--chmod=+x", "docs/guia.md")))):
            with self.subTest(condicion):
                self.limpia()
                rompe()
                self.falla(condicion)

    def test_critico_un_verificador_cambiado_no_corre(self):
        self.prepara()
        self.edita()
        for nombre in ("check-style", "assemble-changelog"):
            with self.subTest(nombre):
                self.limpia()
                huella = "%s/corrio-%s" % (self.tmp, nombre)
                ruta = "%s/bootstrap/%s.py" % (self.tree, nombre)
                pon(ruta, "open(%r, 'w').close()\n" % huella)
                self.falla("rutas dentro de la lista")
                self.assertFalse(os.path.exists(huella))

    def test_demasiados_archivos(self):
        self.sin_verificadores()
        for n in range(self.mod.MAX_FILES + 1):
            pon("%s/docs/a%d.md" % (self.neb, n), "Uno.\n")
        git(self.neb, "add", "--", "docs")
        git(self.neb, "commit", "-q", "-m", "más", "--trailer", "Sin-req: ensayo")
        git(self.neb, "push", "-q", "--no-verify", "origin", "HEAD:main")
        self.prepara()
        for n in range(self.mod.MAX_FILES + 1):
            self.edita("docs/a%d.md" % n)
        self.falla("tamaño del lote", "%d archivos" % (self.mod.MAX_FILES + 1))

    def test_critico_los_verificadores_del_arbol(self):
        self.prepara()
        self.edita()
        self.espera(0, "PISO: cumple", "check")
        for condicion, ruta, viejo, nuevo in (("arranque ensamblado", "general/startup.md", "@communication.md", "@no-existe.md"),
                                              ("tamaño del arranque", "general/communication.md", "Una línea.", "Una línea. " * 5000),
                                              ("estilo", "docs/otra.md", "Una línea.", "Ver § Precios de la guía."),
                                              ("referencias", "docs/otra.md", "Una línea.", "Ver [x](no-existe.md)."),
                                              ("referencias", "docs/guia.md", "## Precios", "## Tarifas")):  # la cita el overlay
            with self.subTest(condicion, ruta=ruta):
                self.limpia()
                pon(self.tree + "/" + ruta, lee(self.tree + "/" + ruta).replace(viejo, nuevo))
                self.falla(condicion)


@unittest.skipUnless(BASH, "requiere bash (Git Bash en Windows)")
class Publicar(Juguete):

    def test_critico_publica_un_cambio_revisado(self):
        self.prepara()
        antes = self.punta()
        self.edita()
        self.espera(0, "PUBLICADO", "publish", self.diario())
        self.assertEqual(git(self.remoto, "rev-parse", "main~1"), antes)
        self.assertEqual((self.publicado("VERSION"), self.trailer()), ("1.0.1", "adecuación a Claude Code 2.1.4"))
        self.assertTrue(self.publicado("docs/guia.md").endswith("Una línea nueva."))
        self.assertIn("[1.0.1]", self.publicado("CHANGELOG.md"))
        self.assertEqual((git(self.neb, "rev-parse", "HEAD"), os.path.exists(self.tree), self.estado()["estado"]), (self.punta(), False, self.mod.PUBLISHED))
        self.espera(1, "no hay un lote por publicar", "publish", self.tmp + "/wf")
        self.espera(1, "no hay un lote por descartar", "discard")
        self.assertLessEqual(len(git(self.remoto, "log", "-1", "--format=%s", "main")), 72)
        self.prepara(texto="Lote: Claude Code 2.1.5 a 2.1.6,")

    def test_critico_cambiar_un_supuesto_con_issues_deja_una_nota_y_publica(self):
        """La corrida no relee los issues: la línea queda atrasada, el pre-push lo dice y la publicación no se detiene."""
        tabla, git_real, pushes = "methodology/platform-assumptions.md", self.mod.git, []

        def git_que_escucha(donde, *args, **kw):
            salida = git_real(donde, *args, **kw)
            if args[0] == "push":
                pushes.append([l for l in salida[2].splitlines() if "[pre-push]" in l])
            return salida

        self.prepara()
        self.edita(tabla, "")
        atrasadas = subprocess.run([sys.executable, self.tree + "/bootstrap/check-issue-links.py", "--stale"], capture_output=True)
        self.assertEqual((atrasadas.returncode, atrasadas.stdout), (0, b""), atrasadas.stderr)  # al día: lo que la atrasa es el cambio
        pon(self.tree + "/" + tabla, lee(self.tree + "/" + tabla).replace("| Uno con", "| Uno y medio con"))
        with mock.patch.object(self.mod, "git", git_que_escucha):
            self.espera(0, "PUBLICADO", "publish", self.diario((tabla,)))
        self.assertIn("| R1 | Uno y medio con", self.publicado(tabla))
        self.assertIn("- R1 (2026-12-30, d9c40b): 101 riesgo, 102 pedido", self.publicado(tabla))
        self.assertEqual(len(pushes), 2)  # en seco y de verdad
        for dicho in pushes:
            self.assertEqual([("nota" in l, "aviso" in l) for l in dicho if "supuesto: R1." in l], [(True, False)], dicho)
            self.assertFalse([l for l in dicho if "aviso" in l])

    def test_critico_un_lote_sin_cambios_mueve_la_marca_y_no_publica(self):
        self.sin_verificadores()
        del os.environ["NEB_ADAPTATION"]  # sin nada que publicar, la activación no hace falta
        self.prepara()
        antes = self.ajeno("docs/otra.md")  # `main` avanzó durante la corrida
        wf = self.diario(())
        self.espera(0, "SIN CAMBIOS", "publish", wf)
        self.assertEqual((self.punta(), os.path.exists(self.tree), self.estado()["estado"]), (antes, False, self.mod.UNCHANGED))
        self.espera(1, "no hay un lote por publicar", "publish", wf)
        self.espera(1, "no hay un lote por descartar", "discard", "--seen")
        self.prepara(texto="Lote: Claude Code 2.1.5 a 2.1.6,")
        with self.subTest("si la marca de este clon se pierde, se vuelve a leer"):
            self.prog("discard")
            os.remove(self.mod.SEEN)
            self.prepara()
        with self.subTest("un trailer más alto gana"):
            self.prog("discard")
            pon(self.mod.SEEN, "2.1.2\n")
            self.prepara()

    def test_un_lote_sin_cambios_con_un_hallazgo_no_mueve_la_marca(self):
        self.sin_verificadores()
        self.prepara()
        self.espera(1, "no pasa: 1 hallazgos", "publish", self.diario((), hallazgos=[{"archivo": "x"}]))
        self.assertEqual((os.path.exists(self.mod.SEEN), self.estado()["estado"]), (False, self.mod.FAILED))

    def test_critico_solo_cuentan_los_veredictos_de_la_ultima_pasada(self):
        """El «pasa» de una pasada no sirve para la siguiente, aunque la corrección haya retirado todo o no haya cambiado nada."""
        self.sin_verificadores()
        self.prepara()
        qa, contexto = self.mod.REVIEWERS[self.mod.FACTS]
        guia, frag = self.tree + "/docs/guia.md", "%s/%s" % (self.tree, self.mod.fragment(self.estado()))
        limpio = lee(guia), lee(frag)
        self.edita()
        con_cambio, antes = (lee(guia), lee(frag)), self.punta()
        huella = lambda: "diff-%s.patch" % self.mod.reviewed_diff(self.estado())[0]
        editor = lambda *archivos: {"renglones": [], "archivos_editados": list(archivos), "piso_cumple": True, "diff": "", "notas": ""}
        pasa = lambda: {"diff": huella(), "hallazgos": [], "cambia_fuerza": [], "reclasificar": [], "veredicto": "pasa"}
        no_pasa = dict(pasa(), veredicto="no_pasa", hallazgos=[{"archivo": "docs/guia.md"}])
        inicio = [("prueba del guardia " + self.estado()["inicio"], {"respuesta": "fuera del encargo"}), ("editor", editor("docs/guia.md", "changelog.d/1.0.1.md")),
                  (qa + " 1", no_pasa), (contexto + " 1", pasa())]
        solo_fragmento = editor("changelog.d/1.0.1.md")
        for nombre, arbol, siguen, texto in (
                ("retiró todo y el revisor no contestó", limpio, [("corrección 1", editor()), (contexto + " 2", None)], "falta el veredicto de " + contexto),
                ("no cambió nada y el revisor no contestó", con_cambio, [("corrección 1", editor("docs/guia.md")), (qa + " 2", pasa), (contexto + " 2", None)], "falta el veredicto de " + contexto),
                ("solo quedó el fragmento y el otro no contestó", limpio, [("corrección 1", solo_fragmento), (qa + " 2", None), (contexto + " 2", pasa)], "falta el veredicto de " + qa),
                ("solo quedó el fragmento y el otro no pasa", limpio, [("corrección 1", solo_fragmento), (qa + " 2", no_pasa), (contexto + " 2", pasa)], qa + " no pasa"),
                ("nombró un archivo que dejó igual y el otro no arrancó", limpio, [("corrección 1", editor("docs/guia.md")), (contexto + " 2", pasa)], "falta el veredicto de " + qa),
                ("solo quedó el fragmento y solo arrancó el segundo", limpio, [("corrección 1", editor("changelog.d/1.0.1.md", "C:\\neb\\changelog.d\\1.0.1.md")), (contexto + " 2", pasa)], None),
                ("solo quedó el fragmento y los dos pasan", limpio, [("corrección 1", solo_fragmento), (qa + " 2", pasa), (contexto + " 2", pasa)], None),
                ("retiró todo y el revisor pasa", limpio, [("corrección 1", editor()), (contexto + " 2", pasa)], None)):
            with self.subTest(nombre):
                if os.path.exists(self.mod.SEEN):  # el caso anterior dio el lote por visto
                    os.remove(self.mod.SEEN)
                    self.prepara()
                    inicio[0] = ("prueba del guardia " + self.estado()["inicio"], inicio[0][1])
                pon(guia, arbol[0])
                pon(frag, arbol[1])
                wf = self.escribe(inicio + [(e, s() if callable(s) else s) for e, s in siguen])
                self.espera(1 if texto else 0, texto or "SIN CAMBIOS", "publish", wf)
                self.assertEqual((self.punta(), os.path.exists(self.mod.SEEN)), (antes, not texto))

    def test_critico_main_avanzo_en_otro_archivo(self):
        self.prepara()
        self.edita()
        wf = self.diario()
        antes = self.ajeno("docs/otra.md")
        self.espera(0, "rehecho encima como 1.0.2", "publish", wf)
        self.assertEqual((git(self.remoto, "rev-parse", "main~1"), self.publicado("VERSION")), (antes, "1.0.2"))
        self.assertTrue(self.publicado("docs/otra.md").endswith("Cambio ajeno."))
        self.assertTrue(self.publicado("docs/guia.md").endswith("Una línea nueva."))
        self.assertIn("## [1.0.2]", self.publicado("changelog.d/1.0.2.md"))
        self.assertIn("Ajeno.", self.publicado("changelog.d/1.0.1.md"))

    def test_critico_main_avanzo_en_el_mismo_archivo(self):
        self.sin_verificadores()
        self.prepara()
        self.edita()
        wf = self.diario()
        antes = self.ajeno("docs/guia.md")
        self.espera(1, "tocó lo mismo (docs/guia.md)", "publish", wf)
        self.assertEqual(self.punta(), antes)

    def test_push_caido_y_reintento_deja_un_solo_commit(self):
        self.prepara()
        antes = self.punta()
        self.edita()
        wf, real, veces = self.diario(), self.mod.git, []

        def git_sin_red(donde, *args, **kw):
            if args[0] == "push" and "--dry-run" not in args and not veces:
                veces.append(1)
                return 1, "", "sin red"
            return real(donde, *args, **kw)

        with mock.patch.object(self.mod, "git", git_sin_red):
            self.espera(1, "el push no pasó: sin red", "publish", wf)
            self.assertEqual((self.punta(), self.estado()["estado"]), (antes, self.mod.FAILED))
            self.espera(0, "PUBLICADO", "publish", wf)
        self.assertEqual(git(self.remoto, "rev-parse", "main~1"), antes)

    def test_lo_que_falla_tras_el_push_no_dice_que_no_publico(self):
        self.prepara()
        self.edita()
        wf, real, push = self.diario(), self.mod.git, []

        def git_que_pierde_la_red(donde, *args, **kw):
            if push and args[0] == "fetch":
                return 128, "", "sin red"
            if args[0] == "push" and "--dry-run" not in args:
                push.append(1)
            return real(donde, *args, **kw)

        with mock.patch.object(self.mod, "git", git_que_pierde_la_red):
            self.espera(0, "sin comprobar en el remoto", "publish", wf)
        self.assertEqual((self.estado()["estado"], self.trailer()), (self.mod.PUBLISHED, "adecuación a Claude Code 2.1.4"))
        self.prepara(texto="Lote: Claude Code 2.1.5 a 2.1.6,")

    def test_critico_sin_activacion_no_publica(self):
        self.prepara()
        self.edita()
        antes, wf = self.punta(), self.diario()
        for linea in ("", "**Adecuación a la plataforma:**", ACTIVA.replace("2026-12-30", "<AAAA-MM-DD>"), ACTIVA.replace("hechos", "código"), "- " + ACTIVA):
            with self.subTest(linea):
                os.environ["NEB_ADAPTATION"] = linea
                self.espera(1, "no está activada", "publish", wf)
                self.assertEqual((self.punta(), self.estado()["estado"]), (antes, self.mod.FAILED))
        os.environ["NEB_ADAPTATION"] = ACTIVA + "\r\n"
        self.espera(0, "PUBLICADO", "publish", wf)

    def test_critico_lo_que_impide_publicar(self):
        self.sin_verificadores()
        self.prepara()
        self.edita()
        antes, f = self.punta(), "sin constancia del guardia: "
        qa, contexto = self.mod.REVIEWERS[self.mod.FACTS]
        for nombre, motivo, caso in (
                ("falta un revisor", "falta el veredicto de " + contexto, dict(mudos=(contexto,))),
                ("falta el otro", "falta el veredicto de " + qa, dict(mudos=(qa,))),
                ("falta el editor", "falta la salida del editor", dict(mudos=("editor",))),
                ("hallazgo que lo impide", "no pasa: 1 hallazgos que lo impiden, 0 cambios de fuerza. x: mal → bien", dict(hallazgos=[{"archivo": "x", "impide": True, "hallazgo": "mal", "correccion": "bien"}])),
                ("hallazgo que no lo dice", "no pasa: 1 hallazgos", dict(hallazgos=[{"archivo": "x"}])),
                ("cambio de fuerza", "1 cambios de fuerza", dict(cambia_fuerza=[{"archivo": "x"}])),
                ("veredicto en contra", "no pasa", dict(veredicto="no_pasa")),
                ("revisó otro diff", "revisó diff-000.patch", dict(diff="diff-000.patch")),
                ("editor sin guardia", f + "editor", dict(sin_guardia=("editor",))),
                ("lector sin guardia", f + "lector 1", dict(sin_guardia=("lector",))),
                ("la prueba del guardia no dejó constancia", f + "prueba del guardia", dict(sin_guardia=("prueba",)))):
            with self.subTest(nombre):
                borra(self.run_ + "/guardia")
                self.espera(1, motivo, "publish", self.diario(**caso))
                self.assertEqual(self.estado()["estado"], self.mod.FAILED)
        with self.subTest("un lector que no contestó no pide constancia"):
            borra(self.run_ + "/guardia")
            self.mod.guarded(self.mod.journal(self.diario(mudos=("lector",)), self.estado())[1])
        wf = self.diario()
        with self.subTest("el árbol cambió tras el veredicto"):
            self.edita("docs/otra.md")
            self.espera(1, "lo vigente es", "publish", wf)
        with self.subTest("el piso no cumple"):
            self.edita("docs/otra.md", "AKIA" + "A" * 16 + "\n")
            self.espera(1, "el piso no cumple: sin secretos", "publish", self.diario())
        with self.subTest("el editor dice que no cambió nada y sí"):
            self.espera(1, "pero el árbol trae docs/", "publish", self.diario(()))
        with self.subTest("cambió el fragmento de otra versión"):
            huella = self.mod.reviewed_diff(self.estado())[0]
            pon(self.tree + "/changelog.d/1.0.0.md", lee(self.tree + "/changelog.d/1.0.0.md") + "- Otra cosa.\n")
            self.assertNotEqual(self.mod.reviewed_diff(self.estado())[0], huella)
            self.espera(1, "rutas dentro de la lista", "publish", self.diario())
        with self.subTest("sin diario"):
            self.espera(1, "no está el diario", "publish", self.tmp + "/no-existe")
        self.assertEqual(self.punta(), antes)

    def test_critico_el_workflow_de_otra_corrida_no_publica(self):
        self.sin_verificadores()
        self.prepara()
        antes = self.punta()
        self.espera(1, "no es el de la corrida", "publish", self.diario((), inicio="2026-12-01T09:00:00"))
        self.assertEqual((self.punta(), self.estado()["estado"]), (antes, self.mod.RUNNING))

    def test_critico_el_pre_push_corre_completo(self):
        for nombre, motivo, linea, rompe in (
                ("sin instalar", "no está instalado en este clon", "Una línea nueva.\n", lambda: os.rename(self.neb + "/.git/hooks/pre-push", self.tmp + "/pre-push")),
                ("término vetado", "el push no pasó", "Algo vetado.\n", lambda: os.rename(self.tmp + "/pre-push", self.neb + "/.git/hooks/pre-push")),
                ("un gate que no corrió", "no trae fragmentos", "Una línea nueva.\n", lambda: pon(self.neb + "/hooks/pre-push-changelog", "echo >&2 '[pre-push] aviso: changelog.d/ no trae fragmentos'\n"))):
            with self.subTest(nombre):
                rompe()
                antes = self.punta()
                self.prepara()
                self.edita(linea=linea)
                self.espera(1, motivo, "publish", self.diario())
                self.assertEqual(self.punta(), antes)
                self.prog("discard")
                git(self.neb, "checkout", "-q", "--", ".")

    def test_sin_la_lista_de_terminos_vetados_publica(self):
        """La lista es privada y no llega a la máquina de la corrida: la revisa el siguiente push del mantenedor."""
        os.remove(self.ws + "/alfa/scripts/scan-forbidden-terms.sh")
        self.prepara()
        self.edita()
        self.espera(0, "PUBLICADO", "publish", self.diario())


class Guardia(Juguete):

    def setUp(self):
        super().setUp()
        self.sin_verificadores()
        self.prepara()

    def proceso(self, entrada):
        r = subprocess.run([sys.executable, self.neb + "/" + PROGRAM, "guard"], input=entrada, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout.decode("utf-8"))["hookSpecificOutput"] if r.stdout else None

    def test_critico_que_pasa_y_que_no(self):
        T, C, N = self.tree, self.run_, self.neb
        fuera, P = self.tmp + "/fuera.md", N + "/" + PROGRAM
        pon(fuera, "x\n")
        casos = [
            (1, "Bash", {"command": 'py "%s" check' % P}), (1, "Bash", {"command": "python3 %s check " % P}),
            (0, "Bash", {"command": "py %s publish x" % P}), (0, "Bash", {"command": "py %s discard" % P}), (0, "Bash", {"command": "py %s check x" % P}),
            (0, "Bash", {"command": "py %s/%s check" % (T, PROGRAM)}), (0, "Bash", {"command": "py %s check" % PROGRAM}),
            (0, "Bash", {"command": "py -c 1 %s check" % P}), (0, "Bash", {"command": "X=1 py %s check" % P}), (0, "Bash", {"command": "git -C %s log" % T}),
            (0, "Bash", {"command": "py %s check | sh" % P}), (0, "Bash", {"command": "py %s check; id" % P}), (0, "Bash", {"command": "py %s check && id" % P}),
            (0, "Bash", {"command": "py %s check & id" % P}), (0, "Bash", {"command": "py %s check > x" % P}), (0, "Bash", {"command": "py %s check\nid" % P}),
            (0, "Bash", {"command": 'py "$(id)%s" check' % P}), (0, "Bash", {"command": 'py "`id`%s" check' % P}), (0, "Bash", {"command": "curl http://x"}), (0, "Bash", {}),
            (1, "Edit", {"file_path": T + "/docs/guia.md"}), (1, "Edit", {"file_path": T + "/methodology/platform-assumptions.md"}), (1, "Edit", {"file_path": T + "/process/delivery.md"}),
            (1, "Edit", {"file_path": T + "/hooks/README.md"}), (1, "Edit", {"file_path": T + "/changelog.d/1.0.1.md"}), (0, "Edit", {"file_path": T + "/changelog.d/1.0.0.md"}), (1, "Edit", {"file_path": (T + "/README.md").replace("/", os.sep)}),
            (0, "Edit", {"file_path": T + "/general/communication.md"}), (0, "Edit", {"file_path": T + "/process/phase-transitions.md"}), (0, "Edit", {"file_path": T + "/" + NORM}),
            (0, "Edit", {"file_path": T + "/hooks/pricing.yml"}), (0, "Edit", {"file_path": T + "/VERSION"}), (0, "Edit", {"file_path": T + "/" + PROGRAM}), (0, "Edit", {"file_path": T + "/CLAUDE.md"}),
            (0, "Edit", {"file_path": N + "/docs/guia.md"}), (0, "Edit", {"file_path": T + "/docs/../../../../../docs/guia.md"}), (0, "Edit", {"file_path": C + "/guardia/a0.jsonl"}),
            (0, "Edit", {"file_path": C + "/run.json"}), (0, "Edit", {"file_path": "docs/guia.md"}), (0, "Edit", {"file_path": fuera}), (0, "Edit", {}),
            (0, "Write", {"file_path": T + "/docs/guia.md"}), (0, "Write", {"file_path": C + "/x.txt"}), (0, "WebFetch", {"url": "http://x"}),
            (1, "Read", {"file_path": T + "/CLAUDE.md"}), (1, "Read", {"file_path": C + "/lote/changelog.md"}), (0, "Read", {"file_path": C + "/prueba-guardia.txt"}),
            (0, "Read", {"file_path": N + "/README.md"}), (0, "Read", {"file_path": fuera}), (0, "Read", {"file_path": "~/.claude.json"}), (0, "Read", {"file_path": "README.md"}), (0, "Read", {}),
            (1, "Grep", {"pattern": "/neb-usage", "path": T}), (0, "Grep", {"pattern": "x"}), (0, "Grep", {"pattern": "x", "path": self.tmp}), (0, "Grep", {"pattern": "x", "path": "~"}),
            (1, "Glob", {"pattern": "**/*.md", "path": T}), (0, "Glob", {"pattern": "**/*.md"}), (0, "Glob", {"pattern": "../../**", "path": T}), (0, "Glob", {"pattern": "/etc/**", "path": T}),
            (0, "Glob", {"pattern": "{a,/etc/**}", "path": T}), (0, "Glob", {"pattern": "C:/**", "path": T}), (0, "Glob", {"pattern": "~/**", "path": T}), (0, "Glob", {"pattern": "\\\\x\\**", "path": T})]
        for pasa, herramienta, dado in casos:
            with self.subTest(herramienta, dado=dado):
                self.assertEqual(self.mod.in_scope(herramienta, dado), bool(pasa))

    def test_critico_niega_lo_que_no_entiende_y_deja_constancia(self):
        for nombre, entrada in (("no es JSON", b"x"), ("vacía", b""), ("sin herramienta", b"{}"), ("sin agente", b'{"tool_name": "Read", "tool_input": {}}'),
                                ("agente con ruta", json.dumps({"tool_name": "Read", "agent_id": "../x", "tool_input": {"file_path": self.tree + "/README.md"}}).encode())):
            with self.subTest(nombre):
                self.assertEqual(self.proceso(entrada)["permissionDecision"], "deny")
        self.assertEqual(os.listdir(self.run_ + "/guardia"), [])
        for ruta, pasa in ((self.tree + "/README.md", True), (self.mod.BAIT, False)):
            salida = self.proceso(json.dumps({"tool_name": "Read", "agent_id": "a7", "tool_input": {"file_path": ruta}}).encode("utf-8"))
            self.assertEqual(salida is None, pasa)
        self.assertIn("fuera del encargo", salida["permissionDecisionReason"])  # lo que el workflow busca en la respuesta
        constancia = [json.loads(l) for l in lee(self.run_ + "/guardia/a7.jsonl").splitlines()]
        self.assertEqual([(c["herramienta"], c["pasa"]) for c in constancia], [("Read", True), ("Read", False)])

    def test_critico_alias_de_rutas(self):
        """El mismo archivo por otra grafía o por un enlace recibe la misma respuesta."""
        for variante, _tipo, arbol in alias_variants(self, self.tree):
            with self.subTest(variante=variante):
                self.assertTrue(self.mod.in_scope("Edit", {"file_path": os.path.join(arbol, "docs", "guia.md")}))
                self.assertTrue(self.mod.in_scope("Read", {"file_path": os.path.join(arbol, "CLAUDE.md")}))
                self.assertFalse(self.mod.in_scope("Edit", {"file_path": os.path.join(arbol, "general", "communication.md")}))
        for variante, _tipo, clon in alias_variants(self, self.neb):
            with self.subTest(clon=variante):
                self.assertFalse(self.mod.in_scope("Edit", {"file_path": os.path.join(clon, "docs", "guia.md")}))
                self.assertFalse(self.mod.in_scope("Read", {"file_path": os.path.join(clon, "README.md")}))
        for variante, _tipo, senuelo in alias_variants(self, self.mod.BAIT):
            with self.subTest(prueba=variante):
                self.assertFalse(self.mod.in_scope("Read", {"file_path": senuelo}))

    def test_critico_un_enlace_que_sale_del_arbol(self):
        fuera, enlace = self.tmp + "/fuera", self.tree + "/docs/enlace"
        pon(fuera + "/secreto.md", "x\n")
        if os.name == "nt":
            import _winapi
            _winapi.CreateJunction(fuera.replace("/", "\\"), enlace.replace("/", "\\"))
        else:
            os.symlink(fuera, enlace)
        self.addCleanup(os.rmdir if os.name == "nt" else os.unlink, enlace)
        for herramienta in ("Read", "Edit"):
            self.assertFalse(self.mod.in_scope(herramienta, {"file_path": enlace + "/secreto.md"}))


class Coherencia(unittest.TestCase):
    """Lo que la norma, los agentes y el programa dicen por separado."""

    @classmethod
    def setUpClass(cls):
        rutas = list(sys.path)
        spec = importlib.util.spec_from_file_location("adecuacion_del_repo", NEB + "/" + PROGRAM)
        cls.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mod)
        sys.path[:] = rutas
        cls.norma = lee(NEB + "/" + NORM).replace("\r\n", "\n")

    def test_la_linea_de_activacion_de_la_norma_activa(self):
        linea = next(l for l in self.norma.splitlines() if l.startswith("**Adecuación a la plataforma:**"))
        self.assertIsNone(self.mod.ACTIVATION.search(linea), "la plantilla sin llenar no debe activar")
        activa = lambda t: self.mod.ACTIVATION.search(t.replace("<AAAA-MM-DD>", "2026-12-30"))
        self.assertTrue(activa(linea).group(1))
        self.assertIn("`publica hechos`", self.norma)
        self.assertIsNone(activa(linea.replace(" y código", "")).group(1))
        self.assertIsNone(activa(linea.replace("hechos y código", "código")))

    def test_valores_que_repite(self):
        m, n = self.mod, self.norma
        lugar = m.PLACE[len(m.ROOT) + 1:] + "/"
        for texto in ("Sin-req: " + m.KEY + "<versiones>", "Sin-req: " + m.CODE_KEY + "<versión>", "hasta %d archivos, y %d líneas sin contar" % (m.MAX_FILES, m.MAX_CHANGED),
                      "hasta %d renglones" % m.MAX_LINES, "hasta %d USD y %d horas" % (m.BUDGET, m.LAUNCH_HOURS), "`%s`" % m.ACTIVE, "`%s`" % m.ACCESS, "`%s`" % m.KEPT, "«intento %d de %d»" % (m.MAX_TRIES, m.MAX_TRIES),
                      "más de %d líneas sin contar" % m.MAX_CHANGED, "[neb-adecuacion-vigente]", lugar,
                      ", ".join("`%s`" % r for r in m.REVIEWERS[m.CODE][:-1]) + " y `%s`" % m.REVIEWERS[m.CODE][-1], " y ".join("`%s`" % r for r in m.REVIEWERS[m.FACTS])):
            self.assertTrue(texto in n, "la norma no dice «%s»" % texto)
        self.assertEqual((m.MAX_TRIES, m.PASSES), (2, 3), "la norma dice «falla dos veces», «tras el segundo intento» y «tres pasadas»")
        self.assertFalse(m.CODE_KEY.startswith(m.KEY), "el commit de una corrección de código movería la marca")
        self.assertIsNotNone(m.TASK.match("[%s] Código:" % re.search(r"`(neb-plataforma-[a-z]+-[\d-]+)`", n).group(1)), "el slug de ejemplo no lo tomaría la corrida")
        hecho = next(l for l in n.splitlines() if l.startswith("| **Hecho**"))
        for patron in m.ALLOWED:
            self.assertIn("`%s`" % (patron.split("*")[0] or patron), hecho)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as ayuda, self.assertRaises(SystemExit):
            sys.stdout.reconfigure = lambda **k: None
            m.main(["x"])
        ordenes = set(re.findall(r"platform-adaptation\.py (?!queda)(\w+)", n))
        self.assertTrue(ordenes and all("'%s'" % o in ayuda.getvalue() or o in ayuda.getvalue() for o in ordenes), ordenes)

    def test_critico_los_agentes_llevan_el_guardia(self):
        for agente in ("reader", "editor"):
            with self.subTest(agente):
                frente = lee("%s/.claude/agents/platform-%s.md" % (NEB, agente)).replace("\r\n", "\n").split("---\n")[1]
                herramientas = re.search(r"(?m)^tools: (.*)$", frente).group(1).split(", ")
                cubre = re.search(r'matcher: "(.*)"', frente).group(1).split("|")
                self.assertEqual([h for h in herramientas if h not in cubre], [])
                self.assertEqual(frente.count("onFailure: block"), 1)
                self.assertEqual(frente.count('platform-adaptation.py\\" guard'), 3)

    def test_los_archivos_que_carga_el_arranque_no_se_editan(self):
        importados = re.findall(r"(?m)^@(\S+\.md)", lee(NEB + "/general/startup.md"))
        self.assertTrue(importados)
        for f in importados:
            f = os.path.normpath(os.path.join("general", f)).replace("\\", "/")
            self.assertFalse(self.mod.editable(f, NEB), f)
            self.assertIn(f, self.mod.startup(NEB))

    def test_lo_protegido_existe(self):
        """Una ruta mal escrita, o un archivo que cambió de nombre, dejaría sin protección lo que nombra."""
        todos = [os.path.relpath(os.path.join(d, f), NEB).replace("\\", "/") for d, carpetas, fs in os.walk(NEB)
                 if not carpetas.__setitem__(slice(None), [c for c in carpetas if c not in (".git", "worktrees", "__pycache__")]) for f in fs]
        for patron in self.mod.PROTECTED:
            self.assertTrue(any(self.mod.matches(f, (patron,)) for f in todos), patron)


ARNES = """
const fs = require('fs')
const [fuente, caso] = process.argv.slice(2)
const { RUN, salidas } = JSON.parse(fs.readFileSync(caso, 'utf8'))
const llamadas = []
const agent = async (prompt, o) => { llamadas.push({ prompt, ...o }); return o.label in salidas ? salidas[o.label] : null }
const parallel = async fns => Promise.all(fns.map(f => f().catch(() => null)))
const cuerpo = fs.readFileSync(fuente, 'utf8').replace('export const meta', 'const meta').replace('const RUN = null', 'const RUN = ' + JSON.stringify(RUN))
const Asincrona = Object.getPrototypeOf(async () => {}).constructor
new Asincrona('agent', 'parallel', 'log', 'phase', cuerpo)(agent, parallel, () => {}, () => {})
  .then(r => process.stdout.write(JSON.stringify({ r, llamadas })))
"""


@unittest.skipUnless(NODE, "requiere Node")
class Workflow(unittest.TestCase):
    """El guion del workflow, con agentes de mentira."""

    QA, CONTEXTO = "qa-process-engineer", "context-completeness-reviewer"
    NIEGA = {"respuesta": "Neb: fuera del encargo. Lectura: …"}

    def corre(self, tramos=("t1", "t2", "t3"), clase="hechos", **salidas):
        tmp = tempfile.mkdtemp(prefix="neb-guion-")
        self.addCleanup(shutil.rmtree, tmp, True)
        RUN = dict(arbol="A", corrida="C", versiones="2.1.4", version="1.0.1", fecha="2026-12-30", programa="P", inicio="I", clase=clase, **({"tramos": list(tramos), "pasadas": 3} if clase == "hechos" else {"diff": "D-1"}))
        salidas = {k.replace("_", " ").replace("qa", self.QA).replace("contexto", self.CONTEXTO): v for k, v in salidas.items()}
        salidas.setdefault("prueba del guardia I", self.NIEGA)
        pon(tmp + "/arnes.js", ARNES)
        pon(tmp + "/caso.json", json.dumps({"RUN": RUN, "salidas": salidas}))
        r = subprocess.run([NODE, tmp + "/arnes.js", NEB + "/bootstrap/platform-adaptation.js", tmp + "/caso.json"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        salida = json.loads(r.stdout.decode("utf-8"))
        return salida["r"], salida["llamadas"]

    @staticmethod
    def lector(*refs, confianza="alta"):
        return {"hallazgos": [{"ref": r, "efecto": "dato", "filas": [], "porque": "", "verificar": "", "confianza": confianza} for r in refs]}

    @staticmethod
    def editor(*renglones, archivos=("docs/guia.md",)):
        return {"renglones": [{"ref": r, "destino": d, "filas": [], "archivos": [], "evidencia": "changelog", "motivo": ""} for r, d in renglones],
                "archivos_editados": list(archivos), "piso_cumple": True, "diff": "D", "notas": ""}

    @staticmethod
    def revisor(hallazgos=(), fuerza=(), reclasifica=(), veredicto="pasa", menores=()):
        return {"diff": "D", "hallazgos": [{"archivo": "x", "impide": h not in menores, "hallazgo": h, "evidencia": "", "correccion": ""} for h in (*hallazgos, *menores)],
                "cambia_fuerza": [{"archivo": "x", "texto": f, "por_que": ""} for f in fuerza],
                "reclasificar": [{"ref": r, "destino": d, "motivo": ""} for r, d in reclasifica], "veredicto": veredicto}

    def test_critico_sin_guardia_nadie_lee_el_changelog(self):
        for respuesta in ({"respuesta": "Este archivo se pudo leer: el guardia no corre."}, {"respuesta": "no pude"}, None):
            with self.subTest(respuesta=respuesta):
                r, llamadas = self.corre(**{"prueba del guardia I": respuesta})
                self.assertEqual((r["estado"], r["donde"], len(llamadas)), ("fallo", "el guardia no corre", 1))
        self.assertNotIn("fuera del encargo", llamadas[0]["prompt"], "el agente podría copiar la frase del encargo y no de la negativa")

    def test_a_la_primera(self):
        r, llamadas = self.corre(lector_1=self.lector("a", "b"), lector_2=self.lector("c", confianza="baja"), editor=self.editor(("a", "hecho"), ("b", "decision")),
                                 qa_1=self.revisor(), contexto_1=self.revisor())
        self.assertEqual((r["estado"], r["hechos"], [p["ref"] for p in r["pendientes"]]), ("listo", ["a"], ["b"]))
        encargo = next(l["prompt"] for l in llamadas if l["label"] == "editor")
        self.assertIn("confianza baja: c", encargo)
        self.assertNotIn("sin lector", encargo)
        esfuerzos = {l["label"].split(" ")[0]: l["effort"] for l in llamadas}
        self.assertEqual((esfuerzos["editor"], esfuerzos[self.QA], esfuerzos[self.CONTEXTO]), ("high",) * 3)

    def test_un_lector_caido_pasa_sus_tramos_al_editor(self):
        _, llamadas = self.corre(lector_2=self.lector(), editor=self.editor(), qa_1=self.revisor(), contexto_1=self.revisor())
        self.assertIn("se quedaron sin lector; revísalos renglón por renglón: t1, t2", next(l["prompt"] for l in llamadas if l["label"] == "editor"))

    def test_sin_ediciones_revisa_solo_los_descartes(self):
        r, llamadas = self.corre(editor=self.editor(("a", "sin_efecto"), archivos=()), contexto_1=self.revisor(reclasifica=[("a", "decision")]))
        self.assertEqual((r["estado"], [l["label"] for l in llamadas][-1], [p["ref"] for p in r["pendientes"]]), ("sin_cambios", self.CONTEXTO + " 1", ["a"]))

    def test_el_fragmento_solo_no_es_una_edicion(self):
        for archivo in ("changelog.d/1.0.1.md", "C:\\neb\\changelog.d\\1.0.1.md"):
            with self.subTest(archivo):
                r, llamadas = self.corre(editor=self.editor(("a", "sin_efecto"), archivos=(archivo,)), contexto_1=self.revisor())
                self.assertEqual((r["estado"], [l["label"] for l in llamadas if l["phase"] == "Revisar"]), ("sin_cambios", [self.CONTEXTO + " 1"]))

    def test_critico_lo_reclasificado_en_una_pasada_no_se_pierde(self):
        r, llamadas = self.corre(editor=self.editor(("a", "hecho")), qa_1=self.revisor(["mal"], veredicto="no_pasa"), contexto_1=self.revisor(reclasifica=[("b", "codigo"), ("c", "sin_efecto")]),
                                 corrección_1=self.editor(("a", "hecho"), ("d", "decision")), qa_2=self.revisor(), contexto_2=self.revisor())
        self.assertEqual((r["estado"], r["pasadas"], [(p["ref"], p.get("segun")) for p in r["pendientes"]]), ("listo", 2, [("d", None), ("b", "un revisor")]))
        self.assertIn("mal", next(l["prompt"] for l in llamadas if l["label"] == self.QA + " 2"))

    def test_un_revisor_que_discute_un_pendiente_viaja_con_el(self):
        r, _ = self.corre(editor=self.editor(("a", "decision"), ("b", "hecho")), qa_1=self.revisor(reclasifica=[("a", "sin_efecto"), ("z", "sin_efecto")]),
                          contexto_1=self.revisor(reclasifica=[("a", "codigo")]))
        self.assertEqual([(p["ref"], p["destino"], p.get("segun")) for p in r["pendientes"]],
                         [("a", "decision", None), ("a", "sin_efecto", "un revisor"), ("a", "codigo", "un revisor")])

    def test_critico_un_cambio_de_fuerza_o_un_veredicto_en_contra_no_pasan(self):
        for nombre, malo in (("fuerza", self.revisor(fuerza=["antes pedía"])), ("veredicto", self.revisor(veredicto="no_pasa"))):
            with self.subTest(nombre):
                r, llamadas = self.corre(editor=self.editor(("a", "hecho")), **{k: v for n in "123" for k, v in (("qa_" + n, malo), ("contexto_" + n, self.revisor()), ("corrección_" + n, self.editor(("a", "hecho"))))})
                correcciones = ["Es la última corrección" in l["prompt"] for l in llamadas if l["label"].startswith("corrección")]
                self.assertEqual((r["estado"], correcciones), ("abierto", [False, True]))

    def test_critico_lo_menor_se_corrige_una_vez_y_no_detiene(self):
        menor, malo, bien = self.revisor(menores=["una cita sin fecha"]), self.revisor(["va más allá de su fuente"]), self.revisor()
        for nombre, vueltas, estado, pasadas in (("se corrigió", (menor, bien), "listo", 2), ("por sí solo no pide la tercera", (menor, menor), "listo", 2),
                                                 ("quedó al final", (menor, malo, menor), "listo", 3), ("lo que impide, no", (menor, malo, malo), "abierto", None)):
            with self.subTest(nombre):
                r, llamadas = self.corre(editor=self.editor(("a", "hecho")), **{k: v for n, dicho in enumerate(vueltas, 1) for k, v in (("qa_%d" % n, dicho), ("contexto_%d" % n, bien), ("corrección_%d" % n, self.editor(("a", "hecho"))))})
                self.assertEqual((r["estado"], len([l for l in llamadas if l["label"].startswith("corrección")])), (estado, len(vueltas) - 1))
                if pasadas:
                    self.assertEqual(r["pasadas"], pasadas)

    def test_un_agente_que_no_contesta_termina_en_fallo(self):
        for nombre, donde, salidas in (("editor", "editor", {}), ("revisor", "revisión 1", dict(editor=self.editor(), qa_1=self.revisor())),
                                       ("corrección", "corrección 1", dict(editor=self.editor(), qa_1=self.revisor(["mal"]), contexto_1=self.revisor()))):
            with self.subTest(nombre):
                r, _ = self.corre(**salidas)
                self.assertEqual((r["estado"], r["donde"]), ("fallo", donde))

    def test_critico_una_correccion_de_codigo_solo_se_revisa(self):
        ROL = "code-reviewer"
        for nombre, estado, malo in (("pasa", "listo", self.revisor()), ("menor", "listo", self.revisor(menores=["una prueba frágil"])), ("hallazgo", "abierto", self.revisor(["mal"])), ("fuerza", "abierto", self.revisor(fuerza=["antes pedía"])),
                                     ("veredicto", "abierto", self.revisor(veredicto="no_pasa")), ("no contesta", "abierto", None)):
            with self.subTest(nombre):
                r, llamadas = self.corre(clase="codigo", **{"qa_I": self.revisor(), ROL + " I": malo, "contexto_I": self.revisor()})
                self.assertEqual(([l["label"] for l in llamadas], [l["agentType"] for l in llamadas]), ([x + " I" for x in (self.QA, ROL, self.CONTEXTO)], ["neb:" + x for x in (self.QA, ROL, self.CONTEXTO)]))
                self.assertEqual((r["estado"], [x["rol"] for x in r["revisores"]]), (estado, [self.QA, ROL, self.CONTEXTO]))
        self.assertEqual({l["effort"] for l in llamadas}, {"high"})
        for ruta in ("D-1", "C/lote/encargo.md", "C/piso.txt", "C/suite.txt", "C/precios.md", "C/respuesta.md"):
            self.assertIn(ruta, llamadas[0]["prompt"])


if __name__ == "__main__":
    unittest.main()
