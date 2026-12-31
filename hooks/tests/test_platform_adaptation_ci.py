#!/usr/bin/env python3
"""test_platform_adaptation_ci.py — lo que rodea a la sesión de la adecuación en GitHub Actions no lleva a `main` lo que no debe
y no pierde el estado (bootstrap/platform-adaptation-ci.py y .github/workflows/platform-adaptation.yml).

Cada máquina de GitHub es un clon propio del remoto de juguete, con su base de pendientes; el piso, el pre-push y el CLI de
pendientes corren de verdad, y la sesión la hace la prueba.
  • el recorrido: montar, trabajar, empacar, probar, entregar y recoger
  • `main` que avanza mientras la sesión trabaja o mientras se prueba el cambio
  • entregar: cada paquete que no debe llegar a `main`, con el remoto intacto y el estado guardado
  • lo que cuenta como intento, y una sesión que se corta
  • recoger: los pendientes y el vigía, sobre una base que ya trae cosas
  • el workflow: qué puede cada trabajo

Framework: unittest (stdlib). Nunca toca la copia de Neb, su remoto ni la carpeta de datos.
  py -m unittest discover -s hooks/tests -p test_platform_adaptation_ci.py
"""
import contextlib
import datetime
import importlib.util
import io
import json
import os
import re
import sqlite3
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _entorno  # noqa: E402,F401 — quita NEB_DATA: la base de pendientes es la que fija cada prueba
import test_platform_adaptation as base  # noqa: E402
import test_platform_adaptation_code as codigo  # noqa: E402
from test_platform_adaptation import git, lee, pon  # noqa: E402

CI, FLUJO, RAMA = "bootstrap/platform-adaptation-ci.py", ".github/workflows/platform-adaptation.yml", "adecuacion-estado"
SLUG, VIGIL = "neb-plataforma-suma-2-1-5", "neb-adecuacion-vigente"
TAREA = {"texto": "[%s] Código: `hooks/lib/suma.py` resta en vez de sumar (`2.1.5#1`)." % SLUG, "abierto": True, "compromiso": None, "notas": [{"nota": "Ya se vio dos veces.", "fecha": "2026-12-29T08:00:00"}]}
HECHOS, CODIGO = "adecuación a Claude Code ", "corrección de código por Claude Code "


def setUpModule():
    base.setUpModule()


def tearDownModule():
    base.tearDownModule()


def carga(clon):
    """El programa de ese clon, como si fuera otra máquina."""
    rutas = list(sys.path)
    spec = importlib.util.spec_from_file_location("adecuacion_en_actions", clon + "/" + CI)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sys.path[:] = rutas
    return mod


@unittest.skipUnless(base.BASH, "requiere bash (Git Bash en Windows)")
class Maquinas(codigo.ConClaude):
    """El remoto trae la rama de estado con una corrección por hacer. Los verificadores del árbol y los gates del
    pre-push, que son lo que más tarda, solo corren donde se prueban."""
    verifica = False

    def setUp(self):
        super().setUp()
        raiz = self.tmp + "/raiz"
        base.repo(raiz)
        pon(raiz + "/pendientes.json", json.dumps([TAREA], ensure_ascii=False))
        git(raiz, "add", "--", "pendientes.json")
        git(raiz, "commit", "-q", "-m", "estado")
        git(raiz, "push", "-q", self.remoto, "HEAD:refs/heads/" + RAMA)
        os.environ.pop("GITHUB_OUTPUT", None)
        self.paquete = self.tmp + "/paquete"

    def clona(self, nombre, rama="main"):
        lugar = self.tmp + "/" + nombre
        base.borra(lugar)
        git(self.tmp, "clone", "-q", "-c", "core.autocrlf=false", "-c", "core.hooksPath=" + lugar + "/.git/hooks", "-c", "user.name=t", "-c", "user.email=t@t", "-b", rama, self.remoto, lugar)
        return lugar

    def maquina(self, nombre):
        os.environ["NEB_DATA"] = self.tmp + "/datos-" + nombre
        mod = carga(self.clona(nombre))
        if not self.verifica:
            real = mod.pa.script

            def script(arbol, guion, *args):
                if guion == "assemble-changelog.py" and not args:  # este escribe: el pre-push compara lo que deja
                    return real(arbol, guion)
                if args[:1] == ("--save-baseline",):
                    pon(args[1], "")
                return 0, ""

            mod.pa.script = script
        return mod

    def ci(self, mod, quiere, texto, *args):
        salida = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", newline="")
        with contextlib.redirect_stdout(salida), mock.patch.object(mod.pa, "download", lambda url: base.CHANGELOG):
            rc = mod.main(list(args))
        salida.flush()
        dicho = salida.buffer.getvalue().decode("utf-8")
        self.assertEqual((rc, texto in dicho), (quiere, True), "%s → %s\n%s" % (args, rc, dicho))
        return dicho

    # ---- la máquina de la sesión

    def monta(self):
        trabaja = self.maquina("trabaja")
        self.neb, self.mod = trabaja.pa.ROOT, trabaja.pa
        self.tree, self.run_ = self.mod.TREE, self.mod.RUN
        self.ci(trabaja, 0, "Montado sobre", "mount", self.clona("estado-1", RAMA))
        if not self.verifica:
            pon(self.neb + "/.git/hooks/pre-push", "#!/bin/sh\necho >&2 '[pre-push] sin gates'\n")
        return trabaja

    def trabaja(self, *pasos):
        def sesion(_started):
            for paso in pasos:
                paso()
            return {"sesion": "s1", "costo": 1.5, "reporte": "listo"}

        with mock.patch.object(self.mod, "open_session", sesion):
            self.espera(0, "listo", "launch", "--changelog", self.log)

    def hechos(self):
        self.prepara()
        self.edita("docs/otra.md")
        self.espera(0, "PUBLICADO", "publish", self.diario(("docs/otra.md",)))

    def arregla(self):
        self.codigo()
        self.corrige()
        self.espera(0, "PUBLICADO", "publish", self.revisa())

    def empaca(self, trabaja, quiere=0, texto="Paquete: "):
        salidas = self.tmp + "/salidas"
        base.borra(self.paquete)
        pon(salidas, "")
        os.environ["GITHUB_OUTPUT"] = salidas
        dicho = self.ci(trabaja, quiere, texto, "pack", self.clona("hoy"), self.paquete)
        self.salidas = dict(l.split("=", 1) for l in lee(salidas).splitlines())
        os.environ["ADAPTATION_SHA"] = self.salidas["sha"]
        return dicho

    # ---- la que entrega

    def entrega(self, quiere=0, texto="PUBLICADO", prueba="success"):
        os.environ["ADAPTATION_RETEST"] = prueba
        return self.ci(self.maquina("publica"), quiere, texto, "deliver", self.paquete, self.clona("estado-2", RAMA))

    def guardado(self, nombre):
        texto = git(self.remoto, "show", "%s:%s" % (RAMA, nombre))
        return json.loads(texto) if nombre.endswith(".json") else texto

    def corridas(self):
        return [json.loads(l) for l in self.guardado("corridas.jsonl").splitlines()]

    def asuntos(self, desde):
        return git(self.remoto, "log", "--reverse", "--format=%(trailers:key=Sin-req,valueonly,separator=%x20)", desde + "..main").splitlines()


class Recorrido(Maquinas):

    def test_critico_de_la_sesion_a_los_pendientes_del_dev(self):
        self.verifica = True
        antes, trabaja = self.punta(), self.monta()
        self.assertEqual(git(self.neb, "remote", "get-url", "origin"), self.neb + "/.claude/worktrees/platform-adaptation/origin.git")

        def pendientes():
            self.pendiente("2-1-6", "[neb-plataforma-otra-%s] Decisión: adoptar lo nuevo. Ver C:/Users/alguien/nota.md y escribir a alguien@cliente.com")
            self.pendiente(texto="Sin slug, por un descuido")

        self.trabaja(self.hechos, pendientes, self.arregla)
        self.assertEqual(self.punta(), antes, "la sesión no publica fuera de su máquina")
        self.assertIn("Nota del 2026-12-29: Ya se vio dos veces.", lee(self.run_ + "/lote/encargo.md"))
        self.assertIn("2 commits por entregar", self.empaca(trabaja))
        self.assertEqual((self.salidas["codigo"], self.punta()), ("si", antes))
        dicho = self.ci(self.maquina("prueba"), 0, "CUMPLE", "retest", self.paquete)
        self.assertEqual(re.findall(r"CUMPLE \w+ · (\w+)", dicho), ["hechos", "codigo"])
        self.entrega()
        self.assertEqual(self.asuntos(antes), [HECHOS + "2.1.4", CODIGO + "2.1.5"])
        self.assertEqual((self.publicado("VERSION"), self.publicado(codigo.PROGRAMA) + "\n", self.punta()), ("1.0.2", codigo.BIEN, self.salidas["sha"]))
        tarea, otra, suelta = self.guardado("pendientes.json")
        self.assertEqual((tarea["abierto"], tarea["texto"], otra["abierto"]), (False, TAREA["texto"], True))
        self.assertTrue(otra["texto"].endswith("Ver [retirado] y escribir a [retirado]"), otra)
        self.assertRegex(suelta["texto"], r"^\[neb-plataforma-\d{4}-\d\d-\d\d-\d+\] Sin slug")
        corrida = self.corridas()[-1]
        self.assertEqual((corrida["costo"], len(corrida["publicado"]), "falla" in corrida), (1.5, 2, False))
        self.assertNotIn(self.tmp, git(self.remoto, "grep", "-h", "", RAMA).replace("\\\\", "/"))
        with self.subTest("la corrida siguiente parte de ahí"):
            self.monta()
            self.prepara(texto="Lote: Claude Code 2.1.5 a 2.1.6,")
            self.assertEqual(self.estado()["intento"], 1)

    def test_un_lote_sin_cambios_mueve_la_marca(self):
        antes, trabaja = self.punta(), self.monta()

        def nada():
            self.prepara()
            self.espera(0, "SIN CAMBIOS", "publish", self.diario(()))

        self.trabaja(nada)
        self.empaca(trabaja)
        self.assertEqual((self.salidas, os.path.exists(self.paquete + "/entrega.bundle")), ({"sha": "", "codigo": "no"}, False))
        self.entrega(texto="", prueba="skipped")
        self.assertEqual((self.punta(), self.guardado("visto"), self.corridas()[-1]["publicado"]), (antes, "2.1.4", []))
        self.monta()
        self.prepara(texto="Lote: Claude Code 2.1.5 a 2.1.6,")

    def test_critico_main_avanza_mientras_la_sesion_trabaja(self):
        trabaja = self.monta()
        self.trabaja(self.hechos, self.arregla)
        antes = self.ajeno("README.md")
        self.empaca(trabaja, texto="2 commits por entregar")
        self.ci(self.maquina("prueba"), 0, "CUMPLE", "retest", self.paquete)
        self.entrega()
        self.assertEqual((self.asuntos(antes), self.publicado("VERSION")), ([HECHOS + "2.1.4", CODIGO + "2.1.5"], "1.0.3"))
        self.assertTrue(self.publicado("README.md").endswith("Cambio ajeno."))
        self.assertFalse(self.guardado("pendientes.json")[0]["abierto"])

    def test_critico_main_avanza_sobre_lo_mismo(self):
        """No se publica, no cuenta como intento, y la corrida siguiente lo vuelve a hacer."""
        for cuando in ("mientras trabaja", "mientras se prueba"):
            with self.subTest(cuando):
                trabaja = self.monta()
                self.trabaja(self.hechos, self.arregla)
                if cuando == "mientras trabaja":
                    antes = self.ajeno("docs/otra.md")
                    self.empaca(trabaja, 1, "0 commits por entregar")
                    self.assertEqual(self.salidas["sha"], "")
                    self.entrega(1, "", prueba="skipped")
                    self.assertIn("no se pudo rehacer encima", self.corridas()[-1]["falla"])
                else:
                    self.empaca(trabaja)
                    antes = self.ajeno("docs/otra.md")
                    self.entrega(1, "main avanzó a")
                tarea = self.guardado("pendientes.json")[0]
                self.assertEqual((self.punta(), tarea["abierto"], tarea["compromiso"]), (antes, True, None))
                self.assertRegex(tarea["notas"][-1]["nota"], "no cuenta como intento: .*(main avanzó|hechos)")
                self.monta()
                self.prepara()
                self.assertEqual(self.estado()["intento"], 1)
                self.prog("discard")
                self.codigo()
                self.assertEqual(self.estado()["intento"], 1)
                self.prog("discard", "--reason", "fin de la prueba")

    def test_critico_la_correccion_no_pasa_en_otro_sistema(self):
        for intento in (1, 2):
            with self.subTest(intento=intento):
                trabaja, antes = self.monta(), self.punta()
                self.trabaja(*((self.hechos, self.arregla) if intento == 1 else (self.arregla,)))
                self.empaca(trabaja)
                self.entrega(1, "no pasó la suite en los demás sistemas (failure)", prueba="failure")
                self.assertEqual(self.asuntos(antes), [HECHOS + "2.1.4"] if intento == 1 else [])
                tarea = self.guardado("pendientes.json")[0]
                self.assertEqual((tarea["abierto"], bool(tarea["compromiso"])), (True, intento == 2))
                self.assertRegex(tarea["notas"][-1]["nota"], r"^El intento %d de 2 no se publicó: .*codigo/%s\.%d\.patch, en la rama %s$" % (intento, SLUG, intento, RAMA))
                self.assertIn("+    return a + b", self.guardado("codigo/%s.%d.patch" % (SLUG, intento)))
                self.assertIn("no pasó la suite", self.corridas()[-1]["falla"])
        self.monta()
        self.codigo(3, "Sin correcciones")

    def test_critico_un_lote_que_no_se_entrega_cuenta_como_intento(self):
        trabaja, antes = self.monta(), self.punta()
        self.trabaja(self.hechos, self.arregla)
        self.empaca(trabaja)
        os.environ["NEB_ADAPTATION"] = ""  # el dev la apagó a media corrida
        self.entrega(1, "no está activada")
        self.assertEqual(self.punta(), antes)
        ultima, tarea = self.guardado("run.json"), self.guardado("pendientes.json")[0]
        self.assertEqual((ultima["estado"], ultima["intento"], tarea["abierto"], tarea["notas"][-1]["nota"][:42]), ("no publicó", 1, True, "No se publicó, y no cuenta como intento: e"))
        os.environ["NEB_ADAPTATION"] = codigo.CON_CODIGO
        self.monta()
        self.prepara(texto="intento 2 de 2")

    def test_critico_una_sesion_que_se_corta(self):
        trabaja, antes = self.monta(), self.punta()
        self.codigo()
        self.corrige()  # y la máquina llega a su límite: ni `check`, ni `launch` alcanzó a anotar
        self.empaca(trabaja, texto="0 commits por entregar")
        self.entrega(texto="", prueba="skipped")
        tarea, corrida = self.guardado("pendientes.json")[0], self.corridas()[-1]
        self.assertIn("El intento 1 de 2 no se publicó: la sesión se cortó antes de terminar", tarea["notas"][-1]["nota"])
        self.assertEqual((self.punta(), corrida["falla"]), (antes, "la corrida se cortó antes de anotar cómo terminó"))
        parche = self.guardado("codigo/%s.1.patch" % SLUG)
        self.assertTrue("+    return a + b" in parche and "+    def test_dos" in parche, "lo nuevo también")
        with self.subTest("y otra que ni siquiera empacó"):
            base.borra(self.paquete)
            self.entrega(1, "la máquina de la sesión no dejó su paquete", prueba="skipped")
            self.assertEqual((self.guardado("pendientes.json")[0], len(self.corridas()), self.corridas()[-1]["publicado"]), (tarea, 2, []))
        with self.subTest("la siguiente la retoma con su nota"):
            self.monta()
            self.codigo()
            self.assertEqual(self.estado()["intento"], 2)
            self.assertIn("la sesión se cortó", lee(self.run_ + "/lote/encargo.md"))


class Entregar(Maquinas):
    """Una sesión engañada puede dejar cualquier paquete: lo que decide es la máquina que entrega."""

    def arma(self, *commits, retoca=None):
        """Un paquete con esos commits: (trailer, {archivo: texto}, versión o None). `retoca` cambia el CHANGELOG ya ensamblado."""
        otra = self.clona("ataque")
        for trailer, archivos, version in commits:
            abierta = self.mod.bump(otra)
            for ruta, texto in archivos.items():
                pon(otra + "/" + ruta, (lee(otra + "/" + ruta) if texto.startswith("+") else "") + texto.lstrip("+"))
            pon(otra + "/changelog.d/%s.md" % abierta, "## [%s] - 2026-12-30\n\n### Changed\n- Algo.\n" % abierta)
            if version:
                pon(otra + "/VERSION", version + "\n")
            self.mod.script(otra, "assemble-changelog.py")
            if retoca:
                pon(otra + "/CHANGELOG.md", retoca(lee(otra + "/CHANGELOG.md")))
            git(otra, "add", "--all", "--", ".")
            git(otra, "commit", "-q", "-m", "algo", *(("--trailer", "Sin-req: " + trailer) if trailer else ()))
        return self.lia(otra)

    def lia(self, otra):
        base.borra(self.paquete)
        pon(self.paquete + "/estado/pendientes.json", json.dumps([TAREA], ensure_ascii=False))
        pon(self.paquete + "/estado/corridas.jsonl", json.dumps({"inicio": "2026-12-30T00:00:00", "fin": "2026-12-30T01:00:00", "reporte": "listo"}) + "\n")
        git(otra, "bundle", "create", "-q", self.paquete + "/entrega.bundle", "main", "^origin/main")
        os.environ["ADAPTATION_SHA"] = git(otra, "rev-parse", "main")
        return otra

    def test_critico_lo_que_no_llega_a_main(self):
        lote, texto, arreglo = HECHOS + "2.1.4", {"docs/otra.md": "+Una línea más.\n"}, {codigo.PROGRAMA: codigo.BIEN, codigo.NUEVA: codigo.FALLA_ANTES}
        rutas, antes = "rutas dentro de la lista", self.punta()
        for nombre, motivo, commits, prueba in (
                ("sin trailer", "no trae el trailer", [("", texto, None)], "success"),
                ("otro trailer", "no trae el trailer", [("ensayo", texto, None)], "success"),
                ("trailer sin versión", "no trae el trailer", [(HECHOS.strip(), texto, None)], "success"),
                ("trailer con algo más", "no trae el trailer", [(lote + " y otra cosa", texto, None)], "success"),
                ("otro flujo de Actions", rutas, [(lote, {".github/workflows/x.yml": "on: push\n"}, None)], "success"),
                ("un programa en un lote de hechos", rutas, [(lote, {codigo.PROGRAMA: codigo.BIEN}, None)], "success"),
                ("un verificador cambiado", rutas, [(lote, {"bootstrap/check-style.py": "open(%r, 'w')\n" % (self.tmp + "/corrio")}, None)], "success"),
                ("el mecanismo", rutas, [(CODIGO + "2.1.5", {base.PROGRAM: "+# más\n"}, None)], "success"),
                ("los textos del arranque", rutas, [(lote, {"general/communication.md": "+Otra regla.\n"}, None)], "success"),
                ("un secreto", "sin secretos ni datos privados", [(lote, {"docs/otra.md": "+ghp_" + "a" * 30 + "\n"}, None)], "success"),
                ("un correo", "sin secretos ni datos privados", [(lote, {"docs/otra.md": "+Escribe a alguien@cliente.com\n"}, None)], "success"),
                ("una IP privada", "sin secretos ni datos privados", [(lote, {"docs/otra.md": "+Entra a 10.0.3.7\n"}, None)], "success"),
                ("una referencia rota", "referencias", [(lote, {"docs/otra.md": "+Ver [x](no-existe.md).\n"}, None)], "success"),
                ("salta de versión", "no abre la versión que sigue", [(lote, texto, "2.0.0")], "success"),
                ("una versión que no existe", "no son de las que siguen a la marca", [(HECHOS + "2.1.99", texto, None)], "success"),
                ("una versión ya vista", "no son de las que siguen a la marca", [(HECHOS + "2.1.3", texto, None)], "success"),
                ("tres commits", "uno o dos commits en línea, y hay 3", [(lote, texto, None)] * 3, "success"),
                ("código que no pasó en otro sistema", "no pasó la suite en los demás sistemas (failure)", [(CODIGO + "2.1.5", arreglo, None)], "failure"),
                ("código sin probar en otro sistema", "no pasó la suite en los demás sistemas (skipped)", [(CODIGO + "2.1.5", arreglo, None)], "skipped"),
                ("código que abre la red", "sin red, programas ni credenciales nuevos", [(CODIGO + "2.1.5", {codigo.PROGRAMA: "+import urllib.request\n"}, None)], "success")):
            with self.subTest(nombre):
                self.verifica = motivo in (rutas, "referencias")
                self.arma(*commits)
                self.entrega(1, motivo, prueba)
                self.assertEqual(self.punta(), antes)
                self.assertIn(motivo, self.corridas()[-1]["falla"])
                self.assertFalse(os.path.exists(self.tmp + "/corrio"))
        with self.subTest("no es el commit que se probó"):
            self.arma((lote, texto, None))
            os.environ["ADAPTATION_SHA"] = antes
            self.entrega(1, "no el commit que se probó")
        with self.subTest("trae una mezcla"):
            otra = self.clona("ataque")
            git(otra, "checkout", "-q", "-b", "rama")
            git(otra, "commit", "-q", "--allow-empty", "-m", "a")
            git(otra, "checkout", "-q", "main")
            git(otra, "merge", "-q", "--no-ff", "-m", "mezcla", "rama")
            self.lia(otra)
            self.entrega(1, "en línea")
        for nombre, retoca in (("vacío", lambda t: "# Changelog\n"), ("con un secreto", lambda t: t + "\nghp_" + "a" * 30 + "\n")):
            with self.subTest("un CHANGELOG " + nombre):
                self.arma((lote, texto, None), retoca=retoca)
                self.entrega(1, "no trae el CHANGELOG que sale de ensamblarlo")
                self.assertEqual(self.punta(), antes)
        with self.subTest("el motivo sale limpio en la bitácora"):
            self.arma((lote + " de alguien@cliente.com", texto, None))
            self.assertNotIn("alguien@", self.entrega(1, "de [retirado]»"))
            self.arma((lote, {"docs/otra.md": "+Ver C:/Users/alguien/x.md aquí.\n"}, None))
            self.assertNotIn("alguien", self.entrega(1, "sin rutas de una máquina"))
        with self.subTest("anuncia commits y no los trae"):
            self.arma((lote, texto, None))
            os.remove(self.paquete + "/entrega.bundle")
            self.entrega(1, "no trae los commits que anunció")
        with self.subTest("solo hechos"):
            self.arma((CODIGO + "2.1.5", arreglo, None))
            os.environ["NEB_ADAPTATION"] = base.ACTIVA
            self.entrega(1, "«codigo» no está activada")
            os.environ["NEB_ADAPTATION"] = codigo.CON_CODIGO
        with self.subTest("el código antes que los hechos"):
            self.arma((CODIGO + "2.1.5", arreglo, None), (lote, texto, None))
            self.entrega(1, "o los dos en ese orden")
            self.assertEqual(self.punta(), antes, "ni el primero: juzgar el segundo correría lo que cambió")
        antes = self.punta()
        with self.subTest("y lo que cumple llega"):
            self.verifica = True
            self.arma((lote, texto, None))
            self.entrega()
            self.assertEqual((self.asuntos(antes), "falla" in self.corridas()[-1]), ([lote], False))

    def test_critico_un_estado_mal_formado_no_borra_el_que_habia(self):
        for archivo, texto in (("entregas.json", "{"), ("estado/pendientes.json", "[1]"), ("estado/run.json", "{"), ("estado/corridas.jsonl", "nada\n"), ("estado/corridas.jsonl", "1\n"), ("estado/corridas.jsonl", "{}\n")):
            with self.subTest(archivo, texto=texto):
                habia, corridas = self.guardado("pendientes.json"), len(git(self.remoto, "log", "--format=%h", RAMA).splitlines())
                self.arma((HECHOS + "2.1.99", {"docs/otra.md": "+Una línea más.\n"}, None))
                pon(self.paquete + "/" + archivo, texto)
                self.entrega(1, "no se pudo guardar")
                self.assertEqual((self.guardado("pendientes.json"), len(git(self.remoto, "log", "--format=%h", RAMA).splitlines())), (habia, corridas + 1))
                self.assertRegex(self.corridas()[-1]["falla"], "no son de las que siguen a la marca.*no se pudo guardar")

    def test_critico_el_estado_no_revela_ni_acepta_lo_ajeno(self):
        self.arma((HECHOS + "2.1.4", {"docs/otra.md": "+Una línea más.\n"}, None))
        llave = "sk-ant-api03-" + "x" * 20
        pon(self.paquete + "/estado/corridas.jsonl", json.dumps({"inicio": "2026-12-30T00:00:00", "fin": "x", "reporte": "con \"%s\" y /home/alguien/x" % llave}) + "\n")
        pon(self.paquete + "/estado/codigo/neb-plataforma-x-2-1-5.1.patch", "+llave = '%s'\n" % llave)
        for ajeno in ("codigo/otro.sh", "codigo/neb-x.1.patch.exe", ".github/workflows/x.yml"):
            pon(self.paquete + "/estado/" + ajeno, "x\n")
        self.entrega()
        self.assertEqual(git(self.remoto, "ls-tree", "-r", "--name-only", RAMA).split(), ["codigo/neb-plataforma-x-2-1-5.1.patch", "corridas.jsonl", "pendientes.json"])
        self.assertEqual(self.corridas()[-1]["reporte"], 'con "[retirado] y [retirado]')
        self.assertIn("+llave = '[retirado]", self.guardado("codigo/neb-plataforma-x-2-1-5.1.patch"))


class Recoger(Maquinas):

    def publica(self, tareas, falla=None, fin="2026-12-30T07:00:00"):
        raiz = self.clona("estado-3", RAMA)
        pon(raiz + "/pendientes.json", json.dumps(tareas, ensure_ascii=False))
        pon(raiz + "/corridas.jsonl", json.dumps(dict({"inicio": "2026-12-30T06:17:00", "fin": fin, "reporte": "listo"}, **({"falla": falla} if falla else {}))) + "\n")
        git(raiz, "add", "--all", "--", ".")
        git(raiz, "commit", "-q", "-m", "estado")
        git(raiz, "push", "-q", "origin", RAMA)

    def recoge(self, laptop):
        self.ci(laptop, 0, "Recogido", "collect")
        con = sqlite3.connect(os.environ["NEB_DATA"] + "/neb.db")
        filas = {t.split("]")[0].strip("["): (i, estado, limite, [n for (n,) in con.execute("SELECT note FROM pending_note WHERE pending_id = ? ORDER BY id", (i,))])
                 for i, t, estado, limite in con.execute("SELECT id, context_origin, status, due_on FROM pending")}
        con.close()
        return filas

    def test_critico_los_pendientes_y_el_vigia(self):
        laptop = self.maquina("laptop")
        ajeno, propio = self.pendiente(texto="[otra-cosa] Del dev."), "[neb-plataforma-%s-2-1-6] Decisión: adoptar lo nuevo."
        self.mod.pd('"ok": true', "curate", "PD-%d" % ajeno, "--compromiso", "2027-02-01")
        cerrada = dict(TAREA, texto=propio % "cerrada", abierto=False)
        self.publica([TAREA, dict(TAREA, texto=propio % "nueva", compromiso="2027-01-06", notas=[]), cerrada, dict(TAREA, texto="Sin slug"), dict(TAREA, texto="[otra-cosa] Pisa lo del dev")])
        filas = self.recoge(laptop)
        self.assertEqual(sorted(filas), sorted(["otra-cosa", SLUG, "neb-plataforma-nueva-2-1-6", VIGIL]))
        self.assertEqual((filas["otra-cosa"][2:], filas[SLUG][1:]), (("2027-02-01", []), ("open", None, ["Ya se vio dos veces."])))
        self.assertEqual((filas["neb-plataforma-nueva-2-1-6"][2], filas[VIGIL][1:]), ("2027-01-06", ("open", "2027-01-07", [])))
        with self.subTest("otra vez no repite nada"):
            self.assertEqual(self.recoge(laptop), filas)
        with self.subTest("cerrado en la corrida, cerrado aquí"):
            nueva = "neb-plataforma-nueva-2-1-6"
            self.publica([TAREA, dict(TAREA, texto=propio % "nueva", abierto=False)])
            self.assertEqual(self.recoge(laptop)[nueva][:2], (filas[nueva][0], "obsolete"))
        with self.subTest("con una nota nueva de la corrida, vencido"):
            self.publica([dict(TAREA, compromiso="2026-12-30", notas=TAREA["notas"] + [{"nota": "El intento 2 de 2 no se publicó", "fecha": "2026-12-31T08:00:00"}])], falla="sin crédito")
            filas = self.recoge(laptop)
            self.assertEqual((filas[SLUG][:3], "El intento 2 de 2 no se publicó" in filas[SLUG][3]), ((filas[SLUG][0], "open", "2026-12-30"), True))
            self.assertEqual(filas[VIGIL][2:], ((datetime.date.today() - datetime.timedelta(days=1)).isoformat(), ["La corrida del 2026-12-30T06:17:00 falló: sin crédito"]))
        with self.subTest("lo que el dev cerró se queda cerrado"):
            self.mod.pd("archive (OK|no-op)", "archive", str(filas[SLUG][0]), "no-longer-applies", "ya no")
            self.assertEqual(self.recoge(laptop)[SLUG][1], "obsolete")
            self.publica([dict(TAREA, notas=[{"nota": "Otra más", "fecha": "2026-12-31T09:00:00"}])])
            self.assertEqual(self.recoge(laptop)[SLUG][1], "obsolete", "aunque la corrida le agregue una nota")
        with self.subTest("una decisión cerrada vuelve solo si trae algo nuevo"):
            cual = "neb-plataforma-otra-2-1-6"
            decision = dict(TAREA, texto=propio % "otra", notas=[])
            self.publica([decision])
            self.mod.pd("archive (OK|no-op)", "archive", str(self.recoge(laptop)[cual][0]), "no-longer-applies", "no")
            self.assertEqual(self.recoge(laptop)[cual][1], "obsolete")
            self.publica([dict(decision, notas=[{"nota": "2.1.7 también la toca", "fecha": "2026-12-31T09:00:00"}])])
            self.assertEqual(self.recoge(laptop)[cual][1], "open")
        with self.subTest("y lo que no es de la corrida no se toca"):
            propio = self.pendiente(texto="[neb-otra-cosa] Del dev, sobre Neb.")
            self.publica([dict(TAREA, texto="[%s] x" % s, abierto=False) for s in ("neb-otra-cosa", VIGIL)])
            filas = self.recoge(laptop)
            self.assertEqual((filas["neb-otra-cosa"][:2], filas[VIGIL][1]), ((propio, "open"), "open"))
        with self.subTest("el vigía vuelve al encender la corrida otra vez"):
            self.mod.pd("archive (OK|no-op)", "archive", str(filas[VIGIL][0]), "no-longer-applies", "apagada")
            self.assertEqual(self.recoge(laptop)[VIGIL][:2], (filas[VIGIL][0], "open"))
        with self.subTest("la siguiente sana deja de avisar"):
            self.publica([TAREA], fin="2026-12-31T07:00:00")
            self.assertEqual(self.recoge(laptop)[VIGIL][2], "2027-01-08")
        for falla in (dict(return_value=None), dict(side_effect=laptop.pendings.DbUnavailable("ocupada", "otra sesión la tiene", "reintentar"))):
            with self.subTest("la base no abre", **falla), mock.patch.object(laptop.pendings, "_db_for_cli", **falla):
                self.ci(laptop, 1, "la base de pendientes no se pudo abrir", "collect")
        with self.subTest("sin consola"), mock.patch.object(sys, "stdout", None), mock.patch.object(sys, "stderr", None):
            rc = laptop.main(["collect"])
            sys.stdout.close()
        self.assertEqual(rc, 0)


class Flujo(unittest.TestCase):
    """Lo que cada trabajo puede, leído del archivo."""

    @classmethod
    def setUpClass(cls):
        cls.texto = lee(base.NEB + "/" + FLUJO).replace("\r\n", "\n")
        partes = re.split(r"(?m)^  (\w+):\n", cls.texto.split("\njobs:\n")[1])
        cls.trabajos = dict(zip(partes[1::2], partes[2::2]))
        cls.mod = carga(base.NEB)

    def test_critico_quien_puede_escribir_no_tiene_modelo_ni_llave(self):
        self.assertEqual(sorted(self.trabajos), ["prueba", "publica", "trabaja"])
        self.assertIn("\npermissions: {}\n", self.texto)
        for nombre, permiso, llave in (("trabaja", "read", True), ("prueba", "read", False), ("publica", "write", False)):
            with self.subTest(nombre):
                trabajo = self.trabajos[nombre]
                self.assertEqual(re.findall(r"permissions:\n      (.*)\n", trabajo), ["contents: " + permiso])
                self.assertEqual("secrets." in trabajo, llave)
                self.assertEqual("install.ps1" in trabajo or " launch " in trabajo, llave)
                copias, guardan = trabajo.count("actions/checkout@"), trabajo.count("persist-credentials: false")
                self.assertEqual(guardan, 0 if nombre == "publica" else copias, "sin eso, la credencial de git queda en disco")

    def test_critico_las_acciones_van_fijas_y_el_texto_ajeno_no_entra_a_una_orden(self):
        usadas = re.findall(r"uses: (\S+)", self.texto)
        self.assertTrue(usadas and all(re.fullmatch(r"actions/[\w-]+@[0-9a-f]{40}", u) for u in usadas), usadas)
        for orden in re.findall(r"run: (?!\|)(.*)|run: \|\n((?:          .*\n)+)", self.texto):
            self.assertEqual([d for d in re.findall(r"\$\{\{ (.*?) \}\}", "".join(orden)) if d != "inputs.lote || 'seguir'"], [])

    def test_lo_que_nombra_existe(self):
        pa = self.mod.pa
        for dicho in ("secrets." + pa.ACCESS, "vars." + pa.ACTIVE, "ref: " + pa.KEPT, "cron: "):
            self.assertIn(dicho, self.texto)
        ordenes = re.findall(r"platform-adaptation(-ci)?\.py (\w+)", self.texto)
        self.assertEqual({(bool(c), o) for c, o in ordenes}, {(True, "mount"), (False, "launch"), (True, "pack"), (True, "retest"), (True, "deliver")})
        opciones = re.search(r"options: \[(.*)\]", self.texto).group(1).split(", ")
        self.assertEqual(opciones, ["seguir", "reintentar", "dar-por-visto"])
        minutos = int(re.search(r"timeout-minutes: (\d+)", self.trabajos["trabaja"]).group(1))
        self.assertTrue(pa.LAUNCH_HOURS * 60 + 60 <= minutos <= 360, "el trabajo no puede acabarse antes que la sesión, ni pasar del tope de GitHub")


if __name__ == "__main__":
    unittest.main()
