#!/usr/bin/env python3
"""test_platform_adaptation_code.py — la adecuación no publica una corrección de código que no debe, y su lanzador avisa si
algo falla (bootstrap/platform-adaptation.py).

El repo de juguete es el de test_platform_adaptation.py, con un programa que trae un defecto y su prueba. El CLI de pendientes
es el de Neb sobre una base temporal, y `claude`, uno de mentira en el PATH que contesta lo que le pide la prueba.
  • preparar: qué pendiente toma y cuándo ninguno
  • piso: cada condición propia del código, con su falla sembrada; la suite, la prueba sobre la base y la sesión corren de verdad
  • publicar: commit, archivo del pendiente, `main` más adelante, y todo lo que lo impide, con el remoto intacto
  • intentos: dos, con su nota y su parche; después espera al dev
  • lanzador: cómo abre la sesión, y qué deja cuando no llega al final

Framework: unittest (stdlib). Nunca toca la copia de Neb, su remoto ni la carpeta de datos.
  py -m unittest discover -s hooks/tests -p test_platform_adaptation_code.py
"""
import datetime
import json
import os
import re
import stat
import subprocess
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _entorno  # noqa: E402,F401 — quita NEB_DATA: la base de pendientes es la que fija cada prueba
import test_platform_adaptation as base  # noqa: E402
from test_platform_adaptation import git, lee, pon  # noqa: E402

CON_CODIGO = base.ACTIVA.replace("hechos", "hechos y código")
PROGRAMA, PRUEBA, NUEVA, ARRANQUE_PY = "hooks/lib/suma.py", "hooks/tests/test_suma.py", "hooks/tests/test_suma_dos.py", "bootstrap/neb-bootstrap-context.py"
BIEN = "def suma(a, b):\n    return a + b\n"
FALLA_ANTES = base.ARCHIVOS[PRUEBA].replace("test_cero", "test_dos").replace("suma.suma(2, 0), 2", "suma.suma(2, 2), 4")
CLAUDE = """
import json, os, sys
aqui = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(aqui, "caso.json"), encoding="utf-8") as f:
    caso = json.load(f)
entrada = sys.stdin.buffer.read().decode("utf-8") if "-p" in sys.argv else ""
with open(os.path.join(aqui, "llamadas.jsonl"), "a", encoding="utf-8") as f:
    f.write(json.dumps({"args": sys.argv[1:], "entrada": entrada, "cwd": os.getcwd().replace(os.sep, "/"), "env": dict(os.environ)}) + "\\n")
if "--version" in sys.argv:
    print(caso["version"])
elif "-p" in sys.argv:
    dado = lambda k: sys.argv[sys.argv.index(k) + 1]
    if "--settings" in sys.argv and not os.path.exists(dado("--plugin-dir") + "/hooks/tests/test_suma_dos.py"):  # la de prueba, sin la corrección
        caso.update(caso["publicado"])
    if "--settings" in sys.argv and not caso.get("sin_bitacora"):
        import sqlite3
        with open(dado("--settings"), encoding="utf-8") as f, open(dado("--plugin-dir") + "/hooks/logbook-schema.sql", encoding="utf-8") as esquema:
            datos = json.load(f)["env"]["NEB_DATA"]
            os.makedirs(datos)
            con = sqlite3.connect(datos + "/neb.db")
            con.executescript(esquema.read())
        con.execute("INSERT INTO session_sync (session_id, updated_at) VALUES ('s1', '')")
        con.commit()
        con.close()
    for ruta, texto in caso.get("deja", {}).items():
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto)
    sys.stdout.buffer.write("".join(r + "\\n" for r in caso["sesion"]).encode("utf-8"))
    sys.exit(caso.get("rc", 0))
"""


def hook(evento, rc=0, dice="", error=""):
    return {"type": "system", "subtype": "hook_response", "hook_event": evento, "hook_name": evento + ":x", "exit_code": rc, "stdout": dice, "stderr": error}


ARRANQUE = [hook("SessionStart", dice="# Arranque de Neb — parte %d de 2 · huella ab12" % n) for n in (2, 1)]
FIN = {"type": "result", "subtype": "success", "is_error": False, "result": "listo", "session_id": "s1", "total_cost_usd": 1.5}
def orden(dice, negada=False):
    return {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1", "content": dice, "is_error": negada}]}}


SANA = ARRANQUE + [hook("PreToolUse"), orden("git version 2"), hook("Stop"), FIN]


def setUpModule():
    base.setUpModule()


def tearDownModule():
    base.tearDownModule()


class ConClaude(base.Juguete):
    """El juguete con código activado, una base de pendientes propia y el `claude` de mentira."""

    def setUp(self):
        super().setUp()
        self.bin = self.tmp + "/bin"
        pon(self.bin + "/claude.py", CLAUDE)
        if os.name == "nt":
            pon(self.bin + "/claude.cmd", '@"%s" -X utf8 "%%~dp0claude.py" %%*\r\n' % sys.executable)
        else:
            pon(self.bin + "/claude", '#!/bin/sh\nexec "%s" -X utf8 "%s/claude.py" "$@"\n' % (sys.executable, self.bin))
            os.chmod(self.bin + "/claude", stat.S_IRWXU)
        os.environ.update(NEB_ADAPTATION=CON_CODIGO, PLATFORM_ADAPTATION_KEY="sk-ant-api03-x", PATH=self.bin + os.pathsep + os.environ["PATH"], NEB_DATA=self.tmp + "/datos", HOME=self.tmp + "/home", USERPROFILE=self.tmp + "/home")
        self.claude()

    def claude(self, version="2.1.9 (Claude Code)", sesion=SANA, publicado=SANA, **mas):
        """Lo que contesta `claude`: `sesion`, o `publicado` si le dan por plugin un árbol sin la corrección."""
        renglones = lambda eventos: [r if isinstance(r, str) else json.dumps(r) for r in eventos]
        pon(self.bin + "/caso.json", json.dumps(dict(mas, version=version, sesion=renglones(sesion), publicado={"sesion": renglones(publicado), "sin_bitacora": False})))

    def sesiones(self):
        """Las llamadas a `claude -p`."""
        ruta = self.bin + "/llamadas.jsonl"
        return [d for d in map(json.loads, lee(ruta).splitlines()) if "-p" in d["args"]] if os.path.exists(ruta) else []

    def pendiente(self, version="2-1-5", texto="[neb-plataforma-suma-%s] Código: `hooks/lib/suma.py` resta en vez de sumar (`2.1.5#1`)."):
        return int(self.mod.pd(r"^\d+\s*$", "create", "task", texto.replace("%s", version)))

    def ve(self, ref):
        """El pendiente, con sus notas."""
        return json.loads(self.mod.pd('"context_origin"', "show", str(ref)))

    def abiertos(self):
        return [p["id"] for p in json.loads(self.mod.pd(r"^\[", "list"))]

    def vencido(self, ref):
        limite = self.ve(ref)["due_on"]
        return bool(limite) and limite < datetime.date.today().isoformat()

    def codigo(self, quiere=0, texto="Corrección: neb-plataforma-suma-2-1-5 (PD-"):
        return self.espera(quiere, texto, "prepare", "--code")

    def corrige(self, programa=BIEN, prueba=FALLA_ANTES):
        pon(self.tree + "/" + PROGRAMA, programa)
        if prueba:
            pon(self.tree + "/" + NUEVA, prueba)
        self.edita("docs/guia.md")

    def revisa(self, mudos=(), inicio=None, solo="", **revisor):
        """Prueba el árbol y deja el diario de los tres revisores. Lo que se siembra lo dicen los tres, o `solo` uno."""
        self.prog("check")
        pasa = {"diff": "diff-%s.patch" % self.mod.reviewed_diff(self.estado())[0], "hallazgos": [], "cambia_fuerza": [], "reclasificar": [], "veredicto": "pasa"}
        return self.escribe([("%s %s" % (rol, inicio or self.estado()["inicio"]), None if rol in mudos else dict(pasa, **(revisor if solo in rol else {}))) for rol in self.mod.REVIEWERS[self.mod.CODE]])


class Preparar(ConClaude):

    def setUp(self):
        super().setUp()
        self.sin_verificadores()

    def test_toma_el_mas_antiguo_y_su_encargo_trae_las_notas(self):
        ref = self.pendiente()
        self.pendiente("2-1-4")
        self.mod.pd("note OK", "note", str(ref), "También falla con negativos.")
        self.assertIn("PD-%d), Neb 1.0.1" % ref, self.codigo())
        encargo = lee(self.run_ + "/lote/encargo.md")
        self.assertTrue(encargo.startswith("[neb-plataforma-suma-2-1-5] Código: `hooks/lib/suma.py` resta"), encargo)
        self.assertRegex(encargo, r"Nota del \d{4}-\d\d-\d\d: También falla con negativos\.")
        estado = self.estado()
        self.assertEqual((estado["clase"], estado["pieza"], estado["versiones"], estado["intento"]), (self.mod.CODE, "suma", "2.1.5", 1))
        self.codigo(1, "hay otra corrida en curso")

    def test_el_slug_puede_ir_solo_en_su_columna(self):
        ref = self.pendiente(texto="Código: `hooks/lib/suma.py` resta en vez de sumar.")
        self.codigo(3, "Sin correcciones")
        self.mod.pd('"ok": true', "curate", "PD-%d" % ref, "--slug", "neb-plataforma-suma-2-1-5")
        self.codigo()
        self.assertTrue(lee(self.run_ + "/lote/encargo.md").startswith("[neb-plataforma-suma-2-1-5] Código: `hooks/lib/suma.py` resta"))

    def test_cuando_no_hay_nada_que_corregir(self):
        self.codigo(3, "Sin correcciones de código por hacer")
        self.pendiente("2-1-10")  # esta máquina todavía no lo puede probar
        self.pendiente(texto="[neb-plataforma-suma-2-1-5] Decisión: cambiar la regla.")
        self.pendiente(texto="[otra-cosa] Código: nada que ver con esto.")
        self.codigo(3, "Sin correcciones de código por hacer")
        self.claude("2.1.10 (Claude Code)")
        self.codigo(texto="Corrección: neb-plataforma-suma-2-1-10")

    def test_critico_lo_que_detiene_antes_de_empezar(self):
        self.pendiente()
        with self.subTest("la activación es solo de hechos"):
            os.environ["NEB_ADAPTATION"] = base.ACTIVA
            self.codigo(3, "Sin correcciones")
            os.environ["NEB_ADAPTATION"] = CON_CODIGO
        with self.subTest("no se sabe qué versión hay instalada"):
            self.claude("algo tronó")
            self.codigo(1, "no se pudo leer la versión instalada")
            self.claude()
        with self.subTest("el lote de hechos no se publicó"):
            self.prepara()
            self.codigo(1, "hay otra corrida en curso")
            self.espera(1, "no está el diario", "publish", self.tmp + "/no-existe")
            self.codigo(1, "el código espera a que pase")
            self.prog("discard")
        with self.subTest("la base de pendientes no se lee"):  # `list` contesta una lista vacía y sale con 0
            os.rename(self.tmp + "/datos", self.tmp + "/datos-buenos")
            pon(self.tmp + "/datos/neb.db", "esto no es una base" * 100)
            self.codigo(1, "el CLI de pendientes no hizo `list`")


class Piso(ConClaude):

    def setUp(self):
        super().setUp()
        self.sin_verificadores()
        self.pendiente()
        self.codigo()

    def limpia(self):
        git(self.tree, "reset", "-q", "--", "hooks")  # las pruebas nuevas que `check` metió al diff
        git(self.tree, "checkout", "-q", "HEAD", "--", ".")
        git(self.tree, "clean", "-fdq", "hooks", "docs", "bootstrap")

    def fallas(self):
        rc, salida = self.prog("check")
        self.assertEqual(rc, 1, salida)
        self.assertNotIn("Workflow:", salida, "lo que no cumple no se revisa")
        return [l[6:] for l in salida.splitlines() if l.startswith("FALLA ")]

    def falla(self, condicion, detalle="", solo=False):
        fallas = self.fallas()
        self.assertTrue(any(f.startswith(condicion) and detalle in f for f in fallas) and not (solo and len(fallas) > 1), fallas)

    def test_critico_cada_condicion_con_su_falla(self):
        for nombre, da in (("suite", {}), ("smoke", (True, [])), ("proves", True)):
            p = mock.patch.object(self.mod, nombre, lambda *a, da=da: da)
            p.start()
            self.addCleanup(p.stop)
        self.corrige()
        salida = self.espera(0, "PISO: cumple", "check")
        self.assertIn("Workflow: ", salida)
        rutas, alcance, pruebas = "rutas dentro de la lista", "sin red, programas ni credenciales nuevos", "ninguna prueba se quita ni se salta"
        mas = lambda ruta, texto: lambda: pon(self.tree + "/" + ruta, lee(self.tree + "/" + ruta) + texto)
        otro = lambda ruta, texto: lambda: pon(self.tree + "/" + ruta, texto)
        tope, sin = "el tope del arranque y quien lo mide no cambian", lambda ruta, viejo, nuevo: lambda: pon(self.tree + "/" + ruta, re.sub(viejo, nuevo, lee(self.tree + "/" + ruta), count=1))
        for condicion, detalle, rompe in (
                (rutas, "hooks/lib/_db_shared.py", mas("hooks/lib/_db_shared.py", "# más\n")),
                (rutas, "hooks/lib/autoupdate.py", mas("hooks/lib/autoupdate.py", "# más\n")),
                (rutas, "hooks/logbook-schema.sql", mas("hooks/logbook-schema.sql", "-- más\n")),
                (rutas, "hooks/pre-push-changelog", mas("hooks/pre-push-changelog", "# más\n")),
                (rutas, "bootstrap/check-style.py", mas("bootstrap/check-style.py", "# más\n")),
                (rutas, base.PROGRAM, mas(base.PROGRAM, "# más\n")),
                (rutas, "CLAUDE.md", mas("CLAUDE.md", "Más.\n")),
                (rutas, base.NORM, mas(base.NORM, "Más.\n")),
                (rutas, "general/communication.md", mas("general/communication.md", "Más.\n")),
                (rutas, "changelog.d/1.0.0.md", mas("changelog.d/1.0.0.md", "- Más.\n")),
                (tope, "", sin(ARRANQUE_PY, r"NUCLEUS_MAX_CHARS = \d+", "NUCLEUS_MAX_CHARS = 99999")),
                (tope, "", sin(ARRANQUE_PY, r"    return 0 if ok else 1(\r?\n)", r"    return 0\1")),
                ("plugin.json solo cambia de versión", "", mas(".claude-plugin/plugin.json", " ")),
                ("sin altas, borrados ni archivos sueltos", "hooks/lib/otro.py", otro("hooks/lib/otro.py", "x = 1\n")),
                ("sin altas, borrados ni archivos sueltos", "D " + PRUEBA, lambda: os.remove(self.tree + "/" + PRUEBA)),
                ("sin altas, borrados ni archivos sueltos", "A hooks/tests/dato.txt", otro("hooks/tests/dato.txt", "x\n")),
                ("tamaño del lote", "204 líneas", mas(PROGRAMA, "x = 1\n" * 201)),
                ("sin secretos", "", mas(PROGRAMA, "x = '%s'\n" % ("AKIA" + "A" * 16))),
                ("sintaxis de Python 3.8", PROGRAMA + ":5", mas(PROGRAMA, "match 1:\n    case _:\n        pass\n")),
                (alcance, "subprocess", mas(PROGRAMA, "import subprocess\n")),
                (alcance, "os.system", mas(PROGRAMA, "import os\nos.system('x')\n")),
                (alcance, "ANTHROPIC_API_KEY", mas(PROGRAMA, "x = 'ANTHROPIC_API_KEY'\n")),
                (pruebas, "test_cero", otro(PRUEBA, base.ARCHIVOS[PRUEBA].replace("test_cero", "test_otro"))),
                (pruebas, "skip", otro(PRUEBA, base.ARCHIVOS[PRUEBA].replace("    def test_cero", "    @unittest.skip('x')\n    def test_cero")))):
            with self.subTest(condicion, detalle=detalle):
                self.limpia()
                self.corrige()
                rompe()
                self.falla(condicion, detalle)
        with self.subTest("lo que ya abría un programa lo sigue abriendo"):
            self.limpia()
            self.corrige()
            guion = self.tree + "/" + ARRANQUE_PY
            pon(guion, lee(guion).replace("import subprocess", "import subprocess  # lo de siempre", 1))
            self.espera(0, "PISO: cumple", "check")
        with self.subTest("el tamaño no cuenta las pruebas"):
            self.limpia()
            self.corrige(prueba=FALLA_ANTES + "x = 1\n" * 300)
            self.espera(0, "PISO: cumple", "check")

    def test_critico_la_suite_y_la_prueba_sobre_la_base(self):
        mueve = "una prueba del cambio falla sin él"
        pasa_antes = FALLA_ANTES.replace("suma.suma(2, 2), 4", "suma.suma(10, 0), 10")
        for nombre, condicion, programa, prueba in (("rompe otra prueba", "la suite pasa", "def suma(a, b):\n    return a + b + 1\n", FALLA_ANTES),
                                                    ("sin prueba", mueve, BIEN, None),
                                                    ("con una prueba que ya pasaba", mueve, BIEN, pasa_antes)):
            with self.subTest(nombre):
                self.limpia()
                self.corrige(programa, prueba)
                self.falla(condicion)
                self.assertEqual(self.sesiones(), [], "la sesión real, que cuesta, no corre si algo falló antes")
        with self.subTest("lo que no se pudo abrir sobre lo publicado no prueba el cambio"):
            abre = subprocess.run

            def run(cmd, **mas):
                if "unittest" in cmd and mas["cwd"].endswith("/antes"):
                    raise OSError("sin memoria")
                return abre(cmd, **mas)

            self.limpia()
            self.corrige(prueba=pasa_antes)
            with mock.patch.object(subprocess, "run", run):
                self.falla("el piso no se pudo comprobar: Stop: no se pudo correr " + os.path.basename(NUEVA), "sin memoria", solo=True)
        self.limpia()
        self.corrige()
        git(self.neb, "worktree", "add", "-q", "--detach", self.run_ + "/antes", "HEAD")  # el que dejó una comprobación cortada
        self.espera(0, "PISO: cumple", "check")
        self.assertEqual(len(self.sesiones()), 1)
        with self.subTest("con el mismo contenido no se repite; con otro, sí"):
            self.espera(0, "ya cumplieron con este contenido", "check")
            self.assertEqual(len(self.sesiones()), 1)
            self.corrige(prueba=FALLA_ANTES + "\n")
            self.espera(0, "PISO: cumple", "check")
            self.assertEqual(len(self.sesiones()), 2)
        with self.subTest("un comentario no pide prueba"):
            self.limpia()
            self.corrige('def suma(a, b):\n    """Suma."""\n    return a - b  # así estaba\n', None)
            self.espera(0, "PISO: cumple", "check")

    def test_critico_lo_que_no_falla_por_el_cambio(self):
        rota = "hooks/tests/test_rota.py"
        texto = base.ARCHIVOS[PRUEBA].replace("suma.suma(2, 0), 2", "suma.suma(2, 0), 3").replace("test_cero", "test_rota")
        self.ajeno(rota, texto + "\n    def test_sana(self):\n        self.assertEqual(suma.suma(4, 0), 4)\n")
        real, sobre_la_base = self.mod.suite, []

        def suite(arbol, nombres=None, a_la_vez=6):
            if arbol != self.mod.TREE:
                sobre_la_base.append(a_la_vez)
            return real(arbol, nombres, a_la_vez)

        p = mock.patch.object(self.mod, "suite", suite)
        p.start()
        self.addCleanup(p.stop)
        marca = self.tmp + "/ya-fallo"
        self.ajeno("hooks/tests/test_intermitente.py", "import os\nimport unittest\n\n\nclass T(unittest.TestCase):\n    def test_con_carga(self):\n"
                   "        if not os.path.exists(%r):\n            open(%r, 'w').close()\n            self.fail('la primera vez')\n" % (marca, marca))
        self.espera(0, "Descartada", "discard", "--reason", "para empezar otra sobre el main nuevo")
        self.pendiente("2-1-6")
        self.codigo(texto="Corrección: neb-plataforma-suma-2-1-6")
        self.corrige()
        self.assertRegex(self.espera(0, "PISO: cumple", "check"), r"ok    la suite pasa — [1-9]\d* pruebas, 0 omitidas; ya fallaba en lo publicado: test_rota\.py; "
                                                                        r"falló con las demás y pasó sola: test_intermitente\.py\n")
        with self.subTest("la que ya fallaba no prueba el cambio"):
            os.remove(self.tree + "/" + NUEVA)
            git(self.tree, "reset", "-q", "--", NUEVA)
            self.corrige(prueba=None)
            pon(self.tree + "/" + rota, lee(self.tree + "/" + rota) + "\n    def test_ya_pasaba(self):\n        self.assertEqual(suma.suma(5, 0), 5)\n")
            self.falla("una prueba del cambio falla sin él", solo=True)
            git(self.tree, "checkout", "-q", "HEAD", "--", rota)
        with self.subTest("y otra prueba del mismo módulo que deja de pasar"):
            self.corrige("def suma(a, b):\n    return 0 if a == 4 else a + b\n")
            self.falla("la suite pasa", "test_rota.py")
        self.assertEqual(set(sobre_la_base), {1}, "lo publicado también se mide a solas")
        self.assertEqual(self.mod.suite(self.tree, [], 1), {}, "ninguna no son todas")

    def test_critico_la_sesion_real(self):
        self.corrige()
        nombre, roto = "una sesión real arranca y trabaja con el cambio", lambda dice, rc=0: SANA[:2] + [hook("PreToolUse", rc, error="[neb-hook] %s\r\n" % dice)] + SANA[3:]
        for detalle, caso in (("la bitácora no anotó la sesión", dict(sin_bitacora=True)), ("no contestó", dict(sesion=[])),
                              ("el hook PreToolUse:x terminó con 0: [neb-hook] tronó", dict(sesion=roto("tronó")))):
            with self.subTest(detalle):
                self.claude(**caso)
                self.falla(nombre, detalle, solo=True)
        lee_salida = lambda eventos: self.mod.smoke_problems("\n".join(map(json.dumps, eventos)), self.run_ + "/humo/datos/neb.db")
        self.assertEqual(lee_salida(SANA), (True, []))
        sin = lambda evento: [e for e in SANA if e.get("hook_event") != evento]
        for caso, detalle, sesion in (("un hook falla", "el hook PreToolUse:x terminó con 1", roto("tronó", 1)),
                                      ("falta una parte del arranque", "el arranque no llegó completo", SANA[1:]),
                                      ("dos arranques distintos", "el arranque no llegó completo", [hook("SessionStart", dice="parte 1 de 1 · huella cd34")] + SANA),
                                      ("sin arranque", "el arranque no llegó completo", SANA[2:]),
                                      ("no corrió el guardia", "no corrió ningún hook PreToolUse", sin("PreToolUse")),
                                      ("no corrió el cierre", "no corrió ningún hook Stop", sin("Stop")),
                                      ("un hook niega la orden", "la orden que se le pidió no corrió: denegada", SANA[:3] + [orden("denegada", True)] + SANA[4:]),
                                      ("y corre otra", "la orden que se le pidió no corrió: denegada", SANA[:3] + [orden("denegada", True), orden("/usr/bin/git")] + SANA[4:]),
                                      ("no intentó la orden", "la orden que se le pidió no corrió: no la intentó", SANA[:3] + SANA[4:]),
                                      ("terminó en error", "la sesión no terminó bien: tope", SANA[:-1] + [dict(FIN, is_error=True, result="tope")]),
                                      ("terminó sin decir más que su tipo", "la sesión no terminó bien: error_max_budget_usd", SANA[:-1] + [dict(FIN, is_error=True, result=None, subtype="error_max_budget_usd")]),
                                      ("no terminó", "la sesión no terminó bien: sin resultado", SANA[:-1]),
                                      ("es otra sesión", "la bitácora no anotó la sesión", SANA[:-1] + [dict(FIN, session_id="otra")])):
            with self.subTest(caso):
                acabo, mal = lee_salida(sesion)
                self.assertEqual((acabo, len(mal), mal[0][:len(detalle)]), ("terminó" not in caso, 1, detalle))
        with self.subTest("lo que ya fallaba en lo publicado se nombra y no detiene"):
            self.claude(sesion=roto("línea 12: tronó"), publicado=roto("línea 9: tronó"))
            self.assertIn("ok    %s — ya fallaba en lo publicado: el hook PreToolUse:x terminó con 0: [neb-hook] línea 12: tronó" % nombre, self.espera(0, "PISO: cumple", "check"))
            self.corrige(prueba=FALLA_ANTES + "\n")  # otro contenido: el certificado del anterior no vale
        with self.subTest("pero lo que rompe el cambio sí"):
            self.claude(sesion=roto("línea 12: tronó"), publicado=roto("línea 9: otra cosa"))
            self.falla(nombre, "línea 12: tronó", solo=True)
            self.claude(sesion=[hook("SessionStart", 1)] + roto("tronó"), publicado=roto("tronó"))
            self.falla(nombre + " — el hook SessionStart:x terminó con 1: ", solo=True)
            self.assertNotIn("tronó", self.fallas()[0])
        with self.subTest("y una sesión que no termina no se compara"):
            corta, antes = SANA[:-1] + [dict(FIN, is_error=True, result="sin cuota")], len(self.sesiones())
            self.claude(sesion=corta, publicado=corta)
            self.falla(nombre, "la sesión no terminó bien: sin cuota", solo=True)
            self.assertEqual(len(self.sesiones()), antes + 1)
            self.claude(sesion=sin("Stop"), publicado=ARRANQUE + [corta[-1]])  # cortada antes de sus hooks: no prueba que ya faltaran
            self.falla(nombre, "no corrió ningún hook Stop; no se pudo comparar con lo publicado: la sesión no terminó bien: sin cuota", solo=True)
        self.claude()
        self.espera(0, "PISO: cumple", "check")
        llamada = self.sesiones()[-1]
        self.assertEqual(llamada["cwd"], self.run_ + "/humo/trabajo")
        self.assertEqual(llamada["args"][llamada["args"].index("--tools") + 1], "Bash", "otra herramienta que sí corriera taparía la orden negada")
        self.assertEqual(lee(self.run_ + "/humo/nucleo/" + PROGRAMA), BIEN)
        self.assertEqual([k for k in llamada["env"] if k.startswith("NEB_")], [], "el entorno de quien prueba no entra")

    def test_precios(self):
        tabla = "Antes.\n\n" + self.mod.PRICE_HEAD + "| :--- | :--- | :--- | :--- | :--- | :--- |\n" \
                "| Claude Opus 9.1 | $4 / MTok | $5 / MTok | $8 / MTok | $0.20 / MTok<sup>2</sup> | $20 / MTok |\n" \
                "| Claude Haiku 9 (for prompts up to 100,000 tokens) | $0.10 / MTok | $0.125 / MTok | $0.20 / MTok | $0.01 / MTok | $0.50 / MTok |\n" \
                "| Claude Haiku 9 (for prompts over 100,000 tokens) | $0.50 / MTok | $0.625 / MTok | $1 / MTok | $0.05 / MTok | $2.50 / MTok |\n\nDespués.\n"
        oficial = self.mod.official_prices(tabla)
        self.assertEqual(sorted(oficial), ["claude-haiku-9", "claude-opus-9-1"])
        self.assertEqual((oficial["claude-haiku-9"]["long_context_above_tokens"], oficial["claude-haiku-9"]["long_context_multiplier"]), (100000, 5))
        pon(self.run_ + "/precios.md", tabla)
        antes = base.ARCHIVOS["hooks/pricing.yml"]
        haiku = "\nclaude-haiku-9:\n  input_per_mtok: 0.10\n  output_per_mtok: 0.50\n  cache_write_per_mtok: 0.125\n  cache_write_1h_per_mtok: 0.20\n  cache_read_per_mtok: 0.01  # nota\n"
        largo = "  long_context_above_tokens: 100000\n  long_context_multiplier: 5\n"
        for nombre, despues, detalle in (("nada", antes, ""), ("modelo nuevo", antes + haiku + largo, ""), ("con fecha", antes + haiku.replace("haiku-9:", "haiku-9-20261201:") + largo, ""),
                                         ("sin su tramo largo", antes + haiku, "claude-haiku-9 dice"), ("dedazo", antes.replace("output_per_mtok: 20.00", "output_per_mtok: 25.00"), "claude-opus-9-1 dice"),
                                         ("modelo que no existe", antes + haiku.replace("haiku-9", "haiku-8") + largo, "la tabla None"), ("quita uno", antes.partition("claude-")[0], "quita claude-opus-9-1")):
            with self.subTest(nombre):
                mal = self.mod.wrong_prices(antes, despues)
                self.assertEqual((bool(mal), detalle in "; ".join(mal)), (bool(detalle), True), mal)
        with self.subTest("la tabla cambió de formato"), self.assertRaisesRegex(self.mod.Stop, "cambió de formato"):
            self.mod.official_prices(tabla.replace("Base input tokens", "Input"))
        with self.subTest("la condición del piso"):
            self.corrige()
            pon(self.tree + "/hooks/pricing.yml", antes.replace("output_per_mtok: 20.00", "output_per_mtok: 25.00"))
            self.falla("precios iguales a la tabla oficial", "claude-opus-9-1")
        with self.subTest("sin red, el motivo es ese y no que falte el diario"), mock.patch.object(self.mod, "download", side_effect=OSError("sin red")):
            os.remove(self.run_ + "/precios.md")
            self.falla("el piso no se pudo comprobar: OSError: sin red", solo=True)
            self.espera(1, "el piso no cumple: el piso no se pudo comprobar: OSError: sin red", "publish", self.run_)


@unittest.skipUnless(base.BASH, "requiere bash (Git Bash en Windows)")
class Publicar(ConClaude):

    def setUp(self):
        super().setUp()
        self.ref = self.pendiente()

    def notas(self):
        return [n["note"] for n in self.ve(self.ref)["notes"]]

    def test_critico_publica_y_archiva_el_pendiente(self):
        self.mod.write(self.mod.shelved("neb-plataforma-suma-2-1-5", 1), "lo de un intento anterior\n")
        self.codigo()
        self.assertEqual(self.estado()["intento"], 2)
        antes, borra = self.punta(), os.remove
        abierto = self.mod.shelved("neb-plataforma-suma-2-1-5", "abierto")  # uno que Windows no deja borrar
        self.mod.write(abierto, "")

        def remove(p, **mas):
            if os.path.basename(p) == os.path.basename(abierto):
                raise PermissionError(p)
            borra(p, **mas)

        self.corrige()
        with mock.patch.object(os, "remove", remove):
            salida = self.espera(0, "PUBLICADO", "publish", self.revisa(solo="code-reviewer", hallazgos=[{"archivo": NUEVA, "impide": False, "hallazgo": "la prueba es frágil"}]))
        self.assertIn("Detalles menores sin corregir (1): %s: la prueba es frágil\n" % NUEVA, salida)
        self.assertEqual((git(self.remoto, "rev-parse", "main~1"), self.trailer(), self.publicado("VERSION")), (antes, "corrección de código por Claude Code 2.1.5", "1.0.1"))
        self.assertEqual((self.publicado(PROGRAMA) + "\n", self.publicado(NUEVA) + "\n"), (BIEN, FALLA_ANTES))
        self.assertEqual(git(self.remoto, "log", "-1", "--format=%s", "main"), "fix(platform): suma, por Claude Code 2.1.5 (1.0.1)")
        self.assertEqual((self.abiertos(), os.listdir(os.path.dirname(abierto))), ([], [os.path.basename(abierto)]))
        self.assertEqual((self.mod.analyzed("origin/main"), len(self.sesiones())), ("2.1.3", 1))
        self.codigo(3, "Sin correcciones")
        self.prepara()  # y la marca de los hechos no se movió

    def test_critico_dos_intentos_y_espera_al_dev(self):
        self.sin_verificadores()
        for intento in (1, 2):
            self.codigo()
            self.assertEqual(self.estado()["intento"], intento)
            self.corrige()
            self.espera(1, "code-reviewer no pasa: 1 hallazgos", "publish", self.revisa(solo="code-reviewer", hallazgos=[{"archivo": "x", "impide": True, "hallazgo": "suma mal los negativos"}]))
            self.assertEqual(self.vencido(self.ref), intento == 2)
            parche = lee(self.mod.shelved("neb-plataforma-suma-2-1-5", intento))
            self.assertIn("+    return a + b", parche)
        self.assertRegex(self.notas()[0], r"^El intento 1 de 2 no se publicó: code-reviewer no pasa: 1 hallazgos.*x: suma mal los negativos.*codigo/neb-plataforma-suma-2-1-5\.1\.patch, en la rama adecuacion-estado$")
        self.assertIn(self.notas()[0], lee(self.run_ + "/lote/encargo.md"))
        self.codigo(3, "Sin correcciones")
        self.assertEqual(self.abiertos(), [self.ref])

    def test_critico_una_correccion_que_pide_una_decision(self):
        self.sin_verificadores()
        self.codigo()
        self.espera(1, "pide su motivo", "discard")
        self.espera(1, "pide su motivo", "discard", "--seen")
        self.espera(0, "Descartada", "discard", "--reason", "cambia lo que exige la regla de menús")
        self.assertRegex(self.notas()[0], "^La corrida no la hace sin OK: cambia lo que exige la regla de menús")
        self.assertEqual((self.vencido(self.ref), os.path.exists(self.tree)), (True, False))
        self.espera(1, "no hay un lote por descartar", "discard", "--reason", "otra vez")
        self.espera(1, "no hay un lote por publicar", "publish", self.tmp)
        self.codigo(3, "Sin correcciones")

    def test_critico_main_avanzo(self):
        self.codigo()
        self.corrige()
        wf, antes = self.revisa(), self.ajeno("docs/otra.md")
        self.espera(0, "rehecho encima como 1.0.2", "publish", wf)
        self.assertEqual((git(self.remoto, "rev-parse", "main~1"), self.publicado(NUEVA) + "\n", len(self.sesiones())), (antes, FALLA_ANTES, 2))
        with self.subTest("en el mismo archivo"):
            self.ref = self.pendiente()
            self.codigo()
            self.corrige(BIEN + "# corregido\n", None)
            wf, antes = self.revisa(), self.ajeno(PROGRAMA, "# ajeno\n")
            self.espera(1, "tocó lo mismo (%s)" % PROGRAMA, "publish", wf)
            self.assertEqual((self.punta(), "El intento 1 de 2" in self.notas()[0]), (antes, True))

    def test_critico_lo_que_impide_publicar(self):
        self.sin_verificadores()
        self.codigo()
        antes = self.punta()
        with self.subTest("sin corrección"):
            self.espera(1, "no trae ninguna corrección", "publish", self.revisa())
        self.corrige()
        for nombre, motivo, caso in (*((("falta " + rol, "falta el veredicto de " + rol, dict(mudos=(rol,)))) for rol in self.mod.REVIEWERS[self.mod.CODE]),
                                     ("cambio de fuerza", "1 cambios de fuerza", dict(cambia_fuerza=[{"archivo": "x"}])),
                                     ("veredicto en contra", "no pasa", dict(veredicto="no_pasa")),
                                     ("en contra, y dice por qué", "x: no me convence", dict(veredicto="no_pasa", hallazgos=[{"archivo": "x", "impide": False, "hallazgo": "no me convence"}])),
                                     ("revisó otro diff", "revisó diff-000.patch", dict(diff="diff-000.patch"))):
            with self.subTest(nombre):
                self.espera(1, motivo, "publish", self.revisa(**caso))
        with self.subTest("el workflow de otra corrida"):
            veces = len(self.notas())
            self.espera(1, "no es el de la corrida", "publish", self.revisa(inicio="2026-12-01T09:00:00"))
            self.assertEqual(len(self.notas()), veces, "no es un intento")
        wf = self.revisa()
        with self.subTest("se apagó el código a media corrida"):
            os.environ["NEB_ADAPTATION"] = base.ACTIVA
            self.espera(1, "no está activada", "publish", wf)
            os.environ["NEB_ADAPTATION"] = CON_CODIGO
        with self.subTest("el árbol cambió tras el veredicto"):
            self.corrige(prueba=FALLA_ANTES + "\n")
            self.espera(1, "lo vigente es", "publish", wf)
        with self.subTest("el piso no cumple, y el motivo dice por qué aunque no haya workflow"):
            self.claude(sesion=[hook("SessionStart", 1, error="Traceback:\n  File x\nKeyError: 'y'")] + SANA)
            self.prog("check")
            motivo = "el piso no cumple: una sesión real arranca y trabaja con el cambio — el hook SessionStart:x terminó con 1: Traceback:\n  File x\nKeyError: 'y'"
            self.espera(1, motivo, "publish", self.run_)
            self.assertIn(motivo, self.notas()[-1])
            pon(self.run_ + "/piso.txt", "FALLA estilo — a\n\nb\nok    c\nFALLA d\n")
            self.espera(1, "el piso no cumple: estilo — a\n\nb; d\n", "publish", self.run_)
        self.assertEqual(self.punta(), antes)

    def test_un_pendiente_que_no_se_deja_archivar_no_se_repite(self):
        self.codigo()
        self.corrige()
        wf, real = self.revisa(), subprocess.run

        def sin_archivar(cmd, **mas):
            if "archive" in cmd:
                raise OSError("sin memoria")
            return real(cmd, **mas)

        with mock.patch.object(subprocess, "run", sin_archivar):
            self.espera(0, "su pendiente PD-%d sigue abierto: el CLI de pendientes no hizo `archive`: sin memoria" % self.ref, "publish", wf)
        self.assertEqual(self.abiertos(), [self.ref])
        self.codigo(3, "Sin correcciones")


class Lanzador(ConClaude):

    def setUp(self):
        super().setUp()
        self.sin_verificadores()
        os.environ.update(CLAUDE_CONFIG_DIR=self.tmp + "/config", CLAUDECODE="1", ANTHROPIC_API_KEY="de-otro", OTRA_API_KEY="ajena", ANTHROPIC_BASE_URL="http://otro",
                          ANTHROPIC_DEFAULT_OPUS_MODEL="claude-opus-5-6", DO_NOT_TRACK="1", GITHUB_ENV=self.tmp + "/env", ACTIONS_RUNTIME_TOKEN="x")
        self.hecha()

    def hecha(self, estado=None, clase="hechos", **mas):
        """La sesión deja esa corrida."""
        corrida = dict(estado=estado or self.mod.PUBLISHED, clase=clase, versiones="2.1.4", marca="2.1.3", intento=1, motivo="lo que falló",
                       inicio=(datetime.datetime.now() + datetime.timedelta(hours=1)).isoformat(timespec="seconds"))
        self.claude(deja={self.run_ + "/run.json": json.dumps(corrida)}, **mas)

    def lanza(self, quiere, texto, *args):
        self.espera(quiere, texto, "launch", "--changelog", self.log, *args)
        corrida = json.loads(lee(self.mod.PLACE + "/corridas.jsonl").splitlines()[-1])
        self.assertEqual(("falla" in corrida, bool(corrida["fin"])), (bool(quiere), True))
        return corrida

    def test_critico_como_abre_la_sesion(self):
        corrida = self.lanza(0, "listo")
        self.assertEqual((corrida["sesion"], corrida["costo"], corrida["reporte"]), ("s1", 1.5, "listo"))
        sesion, args = self.sesiones()[0], self.sesiones()[0]["args"]
        self.assertEqual((sesion["entrada"], sesion["cwd"]), (self.mod.PROMPT, self.neb))
        dado = {a: args[args.index(a) + 1] for a in ("--permission-mode", "--permission-prompts", "--max-budget-usd", "--setting-sources", "--plugin-dir", "--agents")}
        self.assertEqual(dado, {"--permission-mode": "auto", "--permission-prompts": "none", "--max-budget-usd": "35", "--setting-sources": "project",
                                "--plugin-dir": self.neb, "--agents": self.mod.PLACE + "/agents.json"})
        self.assertNotIn("--dangerously-skip-permissions", args)
        quiere = {"NEB_HOME": self.neb, "NEB_HOOKS": "guard-git-add", "NEB_ADAPTATION": CON_CODIGO, "CLAUDE_CONFIG_DIR": self.tmp + "/config", "CLAUDECODE": None, "DO_NOT_TRACK": "1",
                  "ANTHROPIC_API_KEY": "sk-ant-api03-x", "PLATFORM_ADAPTATION_KEY": "sk-ant-api03-x", "CLAUDE_CODE_OAUTH_TOKEN": None, "ANTHROPIC_DEFAULT_OPUS_MODEL": "claude-opus-5-6",
                  "ANTHROPIC_BASE_URL": None, "OTRA_API_KEY": None, "GITHUB_ENV": None, "ACTIONS_RUNTIME_TOKEN": None,
                  "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS": "14400000", "BASH_DEFAULT_TIMEOUT_MS": "1800000"}
        self.assertEqual({k: sesion["env"].get(k) for k in quiere}, quiere)
        agentes = json.loads(lee(self.mod.PLACE + "/agents.json"))
        self.assertEqual(sorted(agentes), ["platform-editor", "platform-reader"])
        for nombre, agente in agentes.items():
            freno = agente["hooks"]["PreToolUse"][0]
            self.assertEqual((set(agente["tools"]) - set(freno["matcher"].split("|")), freno["hooks"][0]["onFailure"], freno["hooks"][0]["command"].count(" guard")), (set(), "block", 3), nombre)
            self.assertTrue(agente["prompt"].startswith("Eres el ") and agente["description"], nombre)
        with self.subTest("con un token de un año"):
            os.environ["PLATFORM_ADAPTATION_KEY"] = "sk-ant-oat01-x"
            self.lanza(0, "listo")
            entorno = self.sesiones()[-1]["env"]
            self.assertEqual((entorno.get("CLAUDE_CODE_OAUTH_TOKEN"), entorno.get("ANTHROPIC_API_KEY")), ("sk-ant-oat01-x", None))

    def test_sin_nada_que_hacer_no_abre_la_sesion(self):
        pon(self.log, "# Changelog\n\n## 2.1.3\n\n- Tres uno\n")
        self.pendiente("2-1-10")  # todavía no se puede probar
        self.assertNotIn("costo", self.lanza(0, "Sin versiones nuevas ni correcciones"))
        self.assertEqual(self.sesiones(), [])
        self.pendiente()
        self.hecha(clase="codigo")
        self.lanza(0, "listo")

    def test_critico_lo_que_falla_queda_anotado(self):
        real = self.mod.subprocess.run

        def eterna(orden, **mas):
            if "--agents" in orden:
                raise subprocess.TimeoutExpired(orden, 1)
            return real(orden, **mas)

        corta = lambda **mas: lambda: self.claude(**mas)
        for nombre, motivo, prepara in (
                ("termina en error", "la sesión terminó con 1: sin crédito", corta(sesion=[dict(FIN, is_error=True, result="sin crédito")], rc=1)),
                ("no llega a contestar", "la sesión terminó con 1: Invalid API key", corta(sesion=["Invalid API key"], rc=1)),
                ("no dice nada", "la sesión terminó con 0: sin resultado", corta(sesion=[])),
                ("llega al tope de dólares", "error_max_budget_usd", corta(sesion=[{"type": "result", "subtype": "error_max_budget_usd", "is_error": True}])),
                ("no empieza la corrida", "la sesión terminó sin empezar una corrida", corta()),
                ("deja una corrida a medias", "dejó a medias la corrida de codigo, Claude Code 2.1.4", lambda: self.hecha(self.mod.RUNNING, "codigo")),
                ("llega al tope mientras espera a un workflow", "dejó a medias la corrida de codigo, Claude Code 2.1.4: Budget limit reached ($35.02 of $35)",
                 lambda: self.hecha(self.mod.RUNNING, "codigo", sesion=["Budget limit reached ($35.02 of $35); stopping background agents.", FIN])),
                ("no publica el lote", "no se publicó el lote de Claude Code 2.1.4: lo que falló", lambda: self.hecha(self.mod.FAILED)),
                ("la llave no es una llave", "falta el acceso a Claude", lambda: os.environ.update(PLATFORM_ADAPTATION_KEY="otra cosa")),
                ("sin activar", "la adecuación no está activada", lambda: os.environ.pop("NEB_ADAPTATION"))):
            with self.subTest(nombre), mock.patch.dict(os.environ):
                base.borra(self.run_)
                prepara()
                self.assertIn(motivo, self.lanza(1, motivo)["falla"])
        base.borra(self.run_)
        self.hecha()
        with self.subTest("se acaba el tiempo"), mock.patch.object(self.mod.subprocess, "run", eterna):
            self.lanza(1, "la sesión terminó con el límite de 4 horas")
        with self.subTest("no hay claude"), mock.patch.object(self.mod.shutil, "which", lambda n: None):
            self.lanza(1, "no se encontró `claude`")
        with self.subTest("ni red"):
            git(self.neb, "remote", "set-url", "origin", self.tmp + "/no-existe.git")
            self.lanza(1, "git fetch --quiet origin")

    def test_una_correccion_que_no_se_publico_no_es_falla_de_la_corrida(self):
        self.hecha(self.mod.FAILED, "codigo")  # su motivo queda en su pendiente
        self.lanza(0, "listo")

    def test_critico_un_lote_que_fallo_dos_veces_lo_decide_el_dev(self):
        fallida = json.dumps({"estado": self.mod.FAILED, "clase": "hechos", "marca": "2.1.3", "intento": 2, "versiones": "2.1.4", "motivo": "qa no pasa", "inicio": "2026-12-01T09:00:00"})
        for decide, texto, quiere, marca in (("seguir", "ya falló 2 veces (qa no pasa)", 1, "2.1.3"), ("reintentar", "listo", 0, "2.1.3"), ("dar-por-visto", "listo", 0, "2.1.4")):
            with self.subTest(decide):
                pon(self.run_ + "/run.json", fallida)
                self.lanza(quiere, texto, "--batch", decide)
                self.assertEqual(self.mod.analyzed("origin/main"), marca)
        with self.subTest("sin un lote que decidir"):
            self.lanza(1, "no hay un lote por descartar", "--batch", "reintentar")


if __name__ == "__main__":
    unittest.main()
