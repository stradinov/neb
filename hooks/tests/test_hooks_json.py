#!/usr/bin/env python3
"""test_hooks_json.py — hooks/hooks.json del plugin contra el dispatcher (6.15.0).

  • cada entrada de un hook opcional usa el mismo nombre en el gate y en el argumento de neb-hook.py,
    y está en el evento que declara neb-hook.py (HOOKS); no falta ninguna
  • el placeholder va entre comillas y la cadena de intérpretes es `python … || python3 … || py -3 …` (8.11.0: el
    lanzador `py`, con versión explícita), con los mismos argumentos en los tres lados de cada entrada `command`;
    las entradas con gate la cierran con `|| exit 1`
  • la cadena en un shell real: sin `python` ni `python3` útiles corre el lado `py -3`, una sola vez, con los
    argumentos y el stdin íntegros; con `python` útil, solo ese lado; sin el guion, una entrada con gate sale con 1
  • el punto de entrada del arranque (`run`) sale con 0 ante una excepción en modo hook (D1 del plan de 8.11.0): con
    código distinto de 0, la cadena volvería a correr el arranque con el intérprete siguiente; deja una línea en
    stderr y el aviso en stdout solo en la parte 1 (o sin `--part`) y fuera de la subsesión interna, también si no
    carga el ensamblador y con un sustituto suelto en el mensaje
  • timeouts: notify-* 10 s, preprocess-prompt 35 s (su `claude -p` interno es de 30 s), guard-* 10 s
  • PreToolUse: guard-git-add (8.23.0), una entrada por herramienta (Bash, PowerShell), cada una con su filtro `if`;
    guard-menu-actor, una sin `if` (la acota el matcher `AskUserQuestion`); todas con `onFailure: continue`
  • el SessionStart: un grupo por matcher (`startup`, `clear`, `compact`), cada uno con una entrada
    `--part k` por parte del arranque (MAX_PARTS de bootstrap/neb-bootstrap-context.py), sin repetidos ni
    `timeout`; y, solo en `startup` y `clear`, al final, la entrada de migración (`neb-migrate.py al-iniciar`,
    7.5.0) con `timeout` 60 y, tras ella, la del espacio de trabajo (`neb-workspace-sync.py al-iniciar`, 8.18.0)
    con `timeout` 15, ambas con la misma cadena de intérpretes
  • el gate en un shell real: unión de NEB_HOOKS y NEB_PROJECT_HOOKS, sin falsos positivos por
    prefijo, stdin íntegro hasta el script

Framework: unittest (stdlib).
  py -m unittest discover -s hooks/tests -p test_hooks_json.py
"""
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sin_registro  # noqa: E402,F401 — sin el registro real de Windows

HERE = os.path.dirname(os.path.abspath(__file__))
HOOKS_DIR = os.path.dirname(HERE)
HOOKS_JSON = os.path.join(HOOKS_DIR, "hooks.json")

_spec = importlib.util.spec_from_file_location("neb_hook", os.path.join(HOOKS_DIR, "neb-hook.py"))
nh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nh)

_spec = importlib.util.spec_from_file_location(
    "neb_bootstrap_context", os.path.join(os.path.dirname(HOOKS_DIR), "bootstrap", "neb-bootstrap-context.py"))
nb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nb)

GATE_RE = re.compile(
    r'^case ",\$NEB_HOOKS,\$NEB_PROJECT_HOOKS," in \*,(?P<gate>[a-z-]+),\*\) '
    r'python "\$\{CLAUDE_PLUGIN_ROOT\}/hooks/neb-hook\.py" (?P<a1>[a-z-]+) \|\| '
    r'python3 "\$\{CLAUDE_PLUGIN_ROOT\}/hooks/neb-hook\.py" (?P<a2>[a-z-]+) \|\| '
    r'py -3 "\$\{CLAUDE_PLUGIN_ROOT\}/hooks/neb-hook\.py" (?P<a3>[a-z-]+) \|\| exit 1 ;; esac$')
BOOTSTRAP_PART = ('python "${CLAUDE_PLUGIN_ROOT}/bootstrap/neb-bootstrap-context.py" --part %d || '
                  'python3 "${CLAUDE_PLUGIN_ROOT}/bootstrap/neb-bootstrap-context.py" --part %d || '
                  'py -3 "${CLAUDE_PLUGIN_ROOT}/bootstrap/neb-bootstrap-context.py" --part %d')
AL_INICIAR = ('python "${CLAUDE_PLUGIN_ROOT}/bootstrap/neb-migrate.py" al-iniciar || '
              'python3 "${CLAUDE_PLUGIN_ROOT}/bootstrap/neb-migrate.py" al-iniciar || '
              'py -3 "${CLAUDE_PLUGIN_ROOT}/bootstrap/neb-migrate.py" al-iniciar')
WORKSPACE_SYNC = ('python "${CLAUDE_PLUGIN_ROOT}/bootstrap/neb-workspace-sync.py" al-iniciar || '
                  'python3 "${CLAUDE_PLUGIN_ROOT}/bootstrap/neb-workspace-sync.py" al-iniciar || '
                  'py -3 "${CLAUDE_PLUGIN_ROOT}/bootstrap/neb-workspace-sync.py" al-iniciar')
# La cadena, en orden. `py -3`: con versión explícita el lanzador no lee el shebang (`#!/usr/bin/env python3`), que en
# los lanzadores 3.11.0–3.11.7 y 3.12.0–3.12.1 lanza el alias de la Microsoft Store, y en todo lanzador desde 3.11
# repite el `python3.exe` del PATH que hizo caer el lado anterior.
INTERPRETES = ("python", "python3", "py -3")
# Una entrada con gate cierra la cadena con `|| exit 1`. Sin el cierre, si ningún lado corre el guion, la entrada sale
# con el código de `py -3`, el último lado: si arranca y no encuentra el guion, con el 2 de Python, que en PreCompact
# impide la compactación y en PostToolUse le pasa a Claude el error del intérprete (supuesto R37); sin `py`, con el del
# shell, que no es 2. Con 1, el error no bloquea y Claude no lo ve, salvo tras un /compact, cuya salida trae el fallo
# de PreCompact y le llega a Claude en el turno siguiente.
GATE_WRAP = re.compile(
    r'^case ",\$NEB_HOOKS,\$NEB_PROJECT_HOOKS," in \*,[a-z-]+,\*\) (?P<inner>.*) \|\| exit 1 ;; esac$')


def _cadena(command):
    """Lo que corre cada lado si `command` (con o sin gate) es la cadena de tres intérpretes con los mismos argumentos
    en los tres lados; None si no lo es."""
    m = GATE_WRAP.match(command)
    lados = (m.group("inner") if m else command).split(" || ")
    if len(lados) != len(INTERPRETES):
        return None
    resto = set()
    for interprete, lado in zip(INTERPRETES, lados):
        if not lado.startswith(interprete + " "):
            return None
        resto.add(lado[len(interprete) + 1:])
    return resto.pop() if len(resto) == 1 else None

sys.path.insert(0, HERE)
from test_neb_root import BASH  # noqa: E402 — bash como lo resuelve Claude Code (Git Bash en Windows)


def _load():
    with open(HOOKS_JSON, encoding="utf-8") as f:
        return json.load(f)["hooks"]


def _optional_entries(hooks):
    """[(evento, matcher, hook_dict)] de las entradas que llaman a neb-hook.py."""
    out = []
    for event, groups in hooks.items():
        for g in groups:
            for h in g["hooks"]:
                if "neb-hook.py" in h.get("command", ""):
                    out.append((event, g.get("matcher"), h))
    return out


class TestEstructura(unittest.TestCase):

    def setUp(self):
        self.hooks = _load()
        self.entries = _optional_entries(self.hooks)

    def test_gate_y_argumento_coinciden(self):
        for event, _, h in self.entries:
            m = GATE_RE.match(h["command"])
            self.assertIsNotNone(m, h["command"])
            self.assertEqual({m.group("gate"), m.group("a1"), m.group("a2"), m.group("a3")}, {m.group("gate")},
                             h["command"])
            self.assertEqual(h["type"], "command")
            self.assertNotIn("shell", h)

    def test_mapa_completo_contra_el_dispatcher(self):
        got = {(GATE_RE.match(h["command"]).group("gate"), event) for event, _, h in self.entries}
        want = {(hook, event) for hook, events in nh.HOOKS.items() for event in events}
        self.assertEqual(got, want)

    def test_save_approved_plan_solo_en_exit_plan_mode(self):
        for event, matcher, h in self.entries:
            if event == "PostToolUse":
                self.assertEqual(matcher, "ExitPlanMode")

    def test_timeouts(self):
        want = {"notify-on-stop": 10, "notify-on-permission": 10, "preprocess-prompt": 35, "guard-git-add": 10,
                "guard-menu-actor": 10}
        for _, _, h in self.entries:
            gate = GATE_RE.match(h["command"]).group("gate")
            self.assertEqual(h.get("timeout"), want.get(gate), gate)

    def test_pre_tool_use_lleva_el_filtro_if_de_su_herramienta(self):
        # Sin `if`, cada llamada de Bash y de PowerShell arrancaría un shell, traiga `git` o no (supuesto R42).
        # AskUserQuestion no lo necesita: el hook revisa toda llamada (supuesto R46).
        pre = {(matcher, GATE_RE.match(h["command"]).group("gate"), h.get("if"))
               for event, matcher, h in self.entries if event == "PreToolUse"}
        self.assertEqual(pre, {("Bash", "guard-git-add", "Bash(git *)"),
                               ("PowerShell", "guard-git-add", "PowerShell(git *)"),
                               ("AskUserQuestion", "guard-menu-actor", None)})
        for event, _, h in self.entries:
            if event != "PreToolUse":
                self.assertNotIn("if", h)

    def test_critico_pre_tool_use_sigue_si_el_hook_falla(self):
        # En Windows sin Git Bash la entrada corre en PowerShell, que no parsea el gate, y un PreToolUse que falla sin
        # `onFailure` puede bloquear la llamada, esté el hook activado o no (supuesto R46).
        pre = [h for g in self.hooks["PreToolUse"] for h in g["hooks"]]
        self.assertEqual(len(pre), 3)
        for h in pre:
            self.assertEqual(h.get("onFailure"), "continue", h["command"])

    def test_session_start_en_partes(self):
        # La plataforma topa cada salida en 10,000 caracteres y fusiona los comandos idénticos:
        # una entrada distinta por parte, tantas como MAX_PARTS (supuesto R1). Un matcher simple por
        # evento, sin alternancia, para no depender de que la versión de Claude Code la acepte.
        ss = self.hooks["SessionStart"]
        self.assertEqual([g["matcher"] for g in ss], ["startup", "clear", "compact"])
        for g in ss:
            hooks = list(g["hooks"])
            # La entrada de migración (7.5.0): última, solo en startup y clear (en compact solo repetiría a media
            # sesión lo que ya intentó el startup), con timeout 60 (supuesto R31: al vencer, la plataforma mata
            # la entrada y su hijo sin entregar salida).
            if g["matcher"] in ("startup", "clear"):
                # La entrada del espacio de trabajo (8.18.0): después de la de migración, en los mismos matchers.
                # No toca la red (lanza un proceso desacoplado, supuesto R40) y su timeout es 15.
                sync = hooks.pop()
                self.assertEqual(sync["command"], WORKSPACE_SYNC, g["matcher"])
                self.assertEqual(sync["type"], "command")
                self.assertEqual(sync.get("timeout"), 15)
                last = hooks.pop()
                self.assertEqual(last["command"], AL_INICIAR, g["matcher"])
                self.assertEqual(last["type"], "command")
                self.assertEqual(last.get("timeout"), 60)
            cmds = [h["command"] for h in hooks]
            self.assertEqual(cmds, [BOOTSTRAP_PART % (k, k, k) for k in range(1, nb.MAX_PARTS + 1)], g["matcher"])
            self.assertEqual(len(set(cmds)), len(cmds))
            for h in hooks:
                self.assertEqual(h["type"], "command")
                self.assertNotIn("timeout", h)

    def test_critico_cadena_de_tres_en_cada_entrada(self):
        # Cuenta las entradas en el texto del archivo, no con el mismo recorrido que las revisa: si el recorrido
        # dejara de ver alguna, el conteo no coincide.
        with open(HOOKS_JSON, encoding="utf-8") as f:
            total = len(re.findall(r'"command"\s*:', f.read()))
        revisadas = 0
        for groups in self.hooks.values():
            for g in groups:
                for h in g["hooks"]:
                    if "command" in h:
                        revisadas += 1
                        self.assertIsNotNone(_cadena(h["command"]), h["command"])
        self.assertGreater(revisadas, 0, "no revisó ninguna entrada")
        self.assertEqual(revisadas, total)

    def test_detector_de_la_cadena(self):
        lado = '"${CLAUDE_PLUGIN_ROOT}/hooks/neb-hook.py" x'
        tres = "python %s || python3 %s || py -3 %s" % (lado, lado, lado)
        gate = 'case ",$NEB_HOOKS,$NEB_PROJECT_HOOKS," in *,x,*) %s ;; esac'
        self.assertEqual(_cadena(tres), lado)
        self.assertEqual(_cadena(gate % (tres + " || exit 1")), lado)
        for malo in ("python %s || python3 %s" % (lado, lado),                       # dos lados
                     "python %s || python3 %s || py -3 %s y" % (lado, lado, lado),   # otro argumento
                     "python3 %s || python %s || py -3 %s" % (lado, lado, lado),     # otro orden
                     "python %s ; python3 %s ; py -3 %s" % (lado, lado, lado),       # sin ||
                     "python %s || python3 %s || py %s" % (lado, lado, lado),        # `py` sin -3: lee el shebang
                     tres + " || exit 1",                                            # exit 1 sin gate
                     gate % tres):                                                   # gate sin exit 1
            self.assertIsNone(_cadena(malo), malo)


STUB = """import os, sys
data = sys.stdin.buffer.read()
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "calls.txt"), "ab") as f:
    f.write(sys.argv[1].encode() + b"|" + data + b"\\n")
"""


@unittest.skipUnless(BASH, "requiere bash (Git Bash en Windows)")
class TestGateEnShell(unittest.TestCase):
    """El comando de hooks.json tal como lo corre Claude Code: placeholder sustituido (con `/`),
    shell POSIX, JSON por stdin. neb-hook.py es un stub que registra cada llamada."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="neb-test-")
        self.addCleanup(shutil.rmtree, self.root, True)
        os.makedirs(os.path.join(self.root, "hooks"))
        with open(os.path.join(self.root, "hooks", "neb-hook.py"), "w", encoding="utf-8") as f:
            f.write(STUB)
        self.cmd = {GATE_RE.match(h["command"]).group("gate"): h["command"]
                    for _, _, h in _optional_entries(_load())}

    def _calls(self):
        try:
            with open(os.path.join(self.root, "calls.txt"), "rb") as f:
                return f.read().decode("utf-8").splitlines()
        except FileNotFoundError:
            return []

    def _run(self, hook, payload, **env):
        command = self.cmd[hook].replace("${CLAUDE_PLUGIN_ROOT}", self.root.replace("\\", "/"))
        e = {k: v for k, v in os.environ.items() if k not in ("NEB_HOOKS", "NEB_PROJECT_HOOKS")}
        e.update(env)
        r = subprocess.run([BASH, "-c", command], input=payload.encode("utf-8"), env=e,
                           capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_activado_por_usuario(self):
        self._run("logbook-sync", '{"a": "ñ→"}', NEB_HOOKS="notify-on-stop,logbook-sync")
        self.assertEqual(self._calls(), ['logbook-sync|{"a": "ñ→"}'])

    def test_activado_por_proyecto(self):
        self._run("save-approved-plan", "{}", NEB_HOOKS="notify-on-stop", NEB_PROJECT_HOOKS="save-approved-plan")
        self.assertEqual(self._calls(), ["save-approved-plan|{}"])

    def test_apagado(self):
        self._run("logbook-sync", "{}")
        self._run("logbook-sync", "{}", NEB_HOOKS="", NEB_PROJECT_HOOKS="")
        self.assertEqual(self._calls(), [])

    def test_sin_falsos_positivos(self):
        self._run("notify-on-stop", "{}", NEB_HOOKS="notify,notify-on-stop-x,on-stop")
        self._run("logbook-sync", "{}", NEB_HOOKS="logbook-sync ", NEB_PROJECT_HOOKS=" logbook-sync")
        self.assertEqual(self._calls(), [])


# Guion que reemplaza a neb-bootstrap-context.py, neb-migrate.py, neb-workspace-sync.py y neb-hook.py: anota qué lado de la cadena lo corrió
# (NEB_TEST_LADO, que fija el intérprete simulado), su nombre, sus argumentos y su stdin.
MARCADOR = """import json, os, sys
data = sys.stdin.buffer.read()
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(root, "marcas.jsonl"), "a", encoding="utf-8") as f:
    f.write(json.dumps({"lado": os.environ.get("NEB_TEST_LADO"), "guion": os.path.basename(__file__),
                        "argv": sys.argv[1:], "stdin": data.decode("utf-8")}, ensure_ascii=False) + "\\n")
"""
SALE_49 = "#!/bin/sh\nexit 49\n"            # el alias de la Microsoft Store: no corre nada y sale con error
CORRE = "#!/bin/sh\nNEB_TEST_LADO=%s\nexport NEB_TEST_LADO\nexec \"%s\" \"$@\"\n"
# El `py` simulado exige `-3` como primer argumento (sin él sale con 49, como si hubiera lanzado el alias) y lo quita.
CORRE_PY = "#!/bin/sh\n[ \"$1\" = -3 ] || exit 49\nshift\nNEB_TEST_LADO=py\nexport NEB_TEST_LADO\nexec \"%s\" \"$@\"\n"
PAYLOAD = '{"hook_event_name": "SessionStart", "a": "ñ→"}'


@unittest.skipUnless(BASH, "requiere bash (Git Bash en Windows)")
class TestCadenaEnShell(unittest.TestCase):
    """Cuatro comandos reales de hooks.json (una parte del arranque, `al-iniciar` de la migración, `al-iniciar` del
    espacio de trabajo y uno con gate) en un shell POSIX,
    con `python`, `python3` y `py` simulados primero en el PATH."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="neb-test-cadena-")
        self.addCleanup(shutil.rmtree, self.root, True)
        for rel in ("bootstrap/neb-bootstrap-context.py", "bootstrap/neb-migrate.py",
                    "bootstrap/neb-workspace-sync.py", "hooks/neb-hook.py"):
            path = os.path.join(self.root, *rel.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(MARCADOR)
        self.bin = os.path.join(self.root, "bin")
        os.makedirs(self.bin)
        startup = next(g for g in _load()["SessionStart"] if g["matcher"] == "startup")["hooks"]
        # Por contenido, no con GATE_RE: la guarda de abajo corre igual contra la cadena de dos y la de tres.
        gate = next(h["command"] for _, _, h in _optional_entries(_load()) if "*,logbook-sync,*)" in h["command"])
        # (comando, guion que debe correr, argumentos, entorno extra)
        self.casos = {
            "parte": (startup[0]["command"], "neb-bootstrap-context.py", ["--part", "1"], {}),
            "al-iniciar": (startup[-2]["command"], "neb-migrate.py", ["al-iniciar"], {}),
            "workspace-sync": (startup[-1]["command"], "neb-workspace-sync.py", ["al-iniciar"], {}),
            "gate": (gate, "neb-hook.py", ["logbook-sync"], {"NEB_HOOKS": "logbook-sync"}),
        }

    def _interpretes(self, **corre):
        """Un guion por intérprete de la cadena: el que figura en `corre` marca su lado y corre el Python de la suite;
        los demás salen con 49 sin correr nada."""
        exe = sys.executable.replace("\\", "/")
        for interprete in INTERPRETES:
            nombre = interprete.split()[0]
            path = os.path.join(self.bin, nombre)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                if not corre.get(nombre):
                    f.write(SALE_49)
                elif nombre == "py":
                    f.write(CORRE_PY % exe)
                else:
                    f.write(CORRE % (nombre, exe))
            os.chmod(path, 0o755)

    def _correr(self, caso):
        command, _guion, _argv, extra = self.casos[caso]
        return self._correr_comando(command, extra)

    def _correr_comando(self, command, extra):
        marcas = os.path.join(self.root, "marcas.jsonl")
        if os.path.exists(marcas):
            os.remove(marcas)
        e = {k: v for k, v in os.environ.items() if k not in ("NEB_HOOKS", "NEB_PROJECT_HOOKS", "NEB_TEST_LADO")}
        e.update(extra)
        e["PATH"] = self.bin + os.pathsep + e.get("PATH", "")
        r = subprocess.run([BASH, "-c", command.replace("${CLAUDE_PLUGIN_ROOT}", self.root.replace("\\", "/"))],
                           input=PAYLOAD.encode("utf-8"), env=e, capture_output=True, timeout=60)
        try:
            with open(marcas, encoding="utf-8") as f:
                return r, [json.loads(line) for line in f if line.strip()]
        except FileNotFoundError:
            return r, []

    def _esperado(self, caso, lado):
        _command, guion, argv, _extra = self.casos[caso]
        return [{"lado": lado, "guion": guion, "argv": argv, "stdin": PAYLOAD}]

    def test_critico_sin_python_ni_python3_corre_el_lado_py(self):
        self._interpretes(py=True)
        for caso in self.casos:
            with self.subTest(caso):
                r, marcas = self._correr(caso)
                self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
                self.assertEqual(marcas, self._esperado(caso, "py"))

    def test_con_python_util_corre_un_solo_lado(self):
        # Guarda de regresión: hoy pasa; cae si los lados se unen con `;` o si un lado corre aunque el anterior salió
        # con 0.
        self._interpretes(python=True, python3=True, py=True)
        for caso in self.casos:
            with self.subTest(caso):
                r, marcas = self._correr(caso)
                self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
                self.assertEqual(marcas, self._esperado(caso, "python"))

    def test_critico_sin_guion_la_entrada_con_gate_sale_con_1(self):
        # Con los tres lados fallando (el guion no existe: Python sale con 2), cada entrada con gate sale con 1. Sin el
        # `|| exit 1` saldría con el 2 de `py`, que en PreCompact impide la compactación y en PostToolUse le pasa a
        # Claude el error del intérprete (supuesto R37).
        os.remove(os.path.join(self.root, "hooks", "neb-hook.py"))
        self._interpretes(py=True)
        entradas = _optional_entries(_load())
        self.assertGreater(len(entradas), 0)
        for event, _matcher, h in entradas:
            gate = re.search(r"\*,([a-z-]+),\*\)", h["command"]).group(1)
            with self.subTest(evento=event, gate=gate):
                r, marcas = self._correr_comando(h["command"], {"NEB_HOOKS": gate})
                self.assertEqual(marcas, [])
                self.assertEqual(r.returncode, 1, r.stderr.decode("utf-8", "replace"))


class TestPuntoDeEntradaDelArranque(unittest.TestCase):
    """`run` (el `__main__` de neb-bootstrap-context.py) sale con 0 ante una excepción en modo hook, con una línea en
    stderr y, en la parte 1 (o sin `--part`) fuera de una subsesión interna, el aviso en stdout; `--check-size`
    (gate 6 del pre-push) conserva su salida de error."""

    AVISO = "**Aviso de Neb (entorno):** el arranque de Neb falló en esta sesión (RuntimeError: error inyectado)"

    def setUp(self):
        # Con --part, el guion lee stdin: aquí corre en este proceso y no debe esperar el de quien corre la suite.
        entrada = mock.patch.object(sys, "stdin", io.StringIO(""))
        entrada.start()
        self.addCleanup(entrada.stop)

    def _entrada(self):
        return getattr(nb, "run", nb.main)      # antes de 8.11.0 el __main__ llamaba a main

    def test_critico_excepcion_en_modo_hook_sale_con_0(self):
        # El error inyectado dentro de main (split_parts): con salida 0, el aviso le llega a Claude y el stderr no
        # (supuesto R37).
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(nb, "is_internal_subsession", return_value=False), \
                mock.patch.object(nb, "_project_opts_out", return_value=False), \
                mock.patch.object(nb, "_blocks", return_value=[(None, None, "arranque\n")]), \
                mock.patch.object(nb, "split_parts", side_effect=RuntimeError("error inyectado")), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = self._entrada()(["--part", "1"])
            except RuntimeError:
                self.fail("la excepción escapa del punto de entrada: el guion saldría con 1")
        self.assertEqual(rc, 0)
        self.assertIn(self.AVISO, out.getvalue())
        self.assertIn("Avísale al dev en tu primera respuesta.", out.getvalue())
        lineas = err.getvalue().splitlines()
        self.assertEqual(len(lineas), 1, err.getvalue())
        self.assertIn("RuntimeError", lineas[0])
        self.assertIn("error inyectado", lineas[0])

    def test_critico_el_aviso_va_solo_en_la_parte_1_y_fuera_de_la_subsesion(self):
        # Las 12 entradas de SessionStart corren el guion: el aviso va una sola vez (parte 1, o sin --part), y nunca en
        # la subsesión del corrector, que no debe recibir instrucciones.
        casos = ((["--part", "1"], False, True), ([], False, True), (["--part", "2"], False, False),
                 (["--part", "1"], True, False))
        for argv, subsesion, con_aviso in casos:
            with self.subTest(argv=argv, subsesion=subsesion):
                out, err = io.StringIO(), io.StringIO()
                with mock.patch.object(nb, "main", side_effect=RuntimeError("error inyectado")), \
                        mock.patch.object(nb, "is_internal_subsession", return_value=subsesion), \
                        contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    try:
                        rc = self._entrada()(argv)
                    except RuntimeError:
                        self.fail("la excepción escapa del punto de entrada: el guion saldría con 1")
                self.assertEqual(rc, 0)
                self.assertEqual(self.AVISO in out.getvalue(), con_aviso, out.getvalue())
                if not con_aviso:
                    self.assertEqual(out.getvalue(), "")
                self.assertEqual(len(err.getvalue().splitlines()), 1, err.getvalue())

    def _corre_copia(self, mutar):
        # El `__main__` del guion, en un subproceso, sobre una copia de bootstrap/, hooks/ y general/ que `mutar`
        # altera. Sin NEB_HOME ni CLAUDE_PLUGIN_ROOT, la copia es su propia raíz; sin las marcas de subsesión ni
        # CLAUDE_PROJECT_DIR, el guion no sale antes por la subsesión o el opt-out.
        raiz = tempfile.mkdtemp(prefix="neb-test-entrada-")
        self.addCleanup(shutil.rmtree, raiz, True)
        ignorar = shutil.ignore_patterns("tests", "__pycache__")
        for d in ("bootstrap", "hooks", "general"):
            shutil.copytree(os.path.join(os.path.dirname(HOOKS_DIR), d), os.path.join(raiz, d), ignore=ignorar)
        mutar(os.path.join(raiz, "bootstrap", "assemble-startup.py"))
        e = {k: v for k, v in os.environ.items() if k not in (
            "NEB_HOME", "CLAUDE_PLUGIN_ROOT", "CLAUDE_PROJECT_DIR", "NEB_INTERNAL_SUBSESSION",
            "CLAUDE_PREPROCESS_RECURSION")}
        e["PYTHONIOENCODING"] = "utf-8"
        r = subprocess.run([sys.executable, os.path.join(raiz, "bootstrap", "neb-bootstrap-context.py"), "--part", "1"],
                           env=e, stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")

    def test_critico_el_guion_sale_con_0_ante_una_excepcion(self):
        # El ensamblador de la copia lanza al ensamblar.
        def lanza(ruta):
            with open(ruta, "a", encoding="utf-8") as f:
                f.write("\n\ndef assemble(*a, **k):\n    raise RuntimeError('error inyectado')\n")
        rc, out, err = self._corre_copia(lanza)
        self.assertEqual(rc, 0, err)
        self.assertIn(self.AVISO, out)
        self.assertNotIn("\r", out)
        self.assertEqual(len(err.splitlines()), 1, err)
        self.assertIn("RuntimeError: error inyectado", err)

    def test_critico_sin_ensamblador_el_guion_avisa(self):
        # La copia no trae assemble-startup.py: `_load_assembler` falla en main y la falla sube a `run`, que sale con
        # 0 y avisa en la parte 1 (8.11.0; antes, main emitía solo un comentario HTML, sin aviso ni stderr).
        rc, out, err = self._corre_copia(os.remove)
        self.assertEqual(rc, 0, err)
        self.assertIn("**Aviso de Neb (entorno):** el arranque de Neb falló en esta sesión (FileNotFoundError", out)
        self.assertIn("Avísale al dev en tu primera respuesta.", out)
        self.assertEqual(len(err.splitlines()), 1, err)
        self.assertIn("FileNotFoundError", err)

    def test_critico_un_sustituto_suelto_no_borra_el_aviso(self):
        # Un sustituto suelto en el mensaje (p. ej. de una ruta que no está en UTF-8). La falla llega por el `main`
        # real, después de `_utf8_stdout`, que deja stdout y stderr en UTF-8 estricto, como en el guion: sin escapar
        # el mensaje se pierden el aviso y la línea de stderr, cada uno en su `try` interno. Stdout y stderr de
        # bytes, abiertos como los abre Python (stderr con `backslashreplace`).
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", newline="")
        err = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", errors="backslashreplace", newline="")
        visto = {}

        def falla():
            visto["errors"] = sys.stderr.errors     # el modo de stderr en el momento de la falla
            raise RuntimeError("falla \udcff")

        with mock.patch.object(nb, "_project_opts_out", side_effect=falla), \
                mock.patch.object(nb, "is_internal_subsession", return_value=False), \
                mock.patch.object(sys, "stdout", out), mock.patch.object(sys, "stderr", err):
            rc = self._entrada()(["--part", "1"])
        out.flush()
        err.flush()
        # Precondición: sin stderr estricto, la línea de stderr pasaría sin escapar el mensaje.
        self.assertEqual(visto.get("errors"), "strict",
                         "la falla debe llegar después de `_utf8_stdout` (stderr en UTF-8 estricto); si `main` cambió "
                         "de orden, mueve el punto de inyección")
        texto = out.buffer.getvalue().decode("utf-8")
        self.assertEqual(rc, 0)
        self.assertIn("el arranque de Neb falló en esta sesión (RuntimeError: falla \\udcff)", texto)
        lineas = err.buffer.getvalue().decode("utf-8").splitlines()
        self.assertEqual(len(lineas), 1, lineas)
        self.assertIn("RuntimeError: falla \\udcff", lineas[0])

    def test_check_size_conserva_la_salida_de_error(self):
        # Guarda de regresión: hoy pasa; cae si `run` también se tragara la falla del gate 6.
        with mock.patch.object(nb, "_check_size", side_effect=RuntimeError("error inyectado")), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            try:
                rc = self._entrada()(["--check-size", "--root", "x"])
            except RuntimeError:
                rc = 1                          # escapa: el intérprete sale con 1
        self.assertNotEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
