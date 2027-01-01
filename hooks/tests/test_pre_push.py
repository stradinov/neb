#!/usr/bin/env python3
"""test_pre_push.py — el pre-push valida lo que se publica, no la copia (hooks/pre-push-changelog).

El hook toma de la entrada estándar el rango de cada ref y corre las compuertas sobre el árbol del commit
que se empuja, extraído a un temporal. Repo git temporal con un árbol mínimo tipo neb cuyos scripts de
compuerta son stubs: cada uno anota en STUB_LOG que corrió (y sobre qué raíz) y falla si su raíz trae el
marcador FAIL_G<n>; la compuerta 5 falla si VERSION y plugin.json no coinciden. Remoto bare temporal.
  • commit sano con la copia sucia pasa; commit con defecto con la copia «arreglada» bloquea (gates 1, 2, 4, 5, 6, 7, 10)
  • HEAD separado y `git push <remoto> otra-rama` validan la ref empujada (git push real)
  • gate 3 por ref: fragmento ausente, en el commit o solo en la copia; dos refs al mismo SHA
  • ref nueva, borrado, stdin vacío, varias refs, tag anotado, remote sha desconocido, push a una URL
  • higiene: el temporal se borra y la copia y su índice quedan intactos
  • sin Python (ni py ni python3): bloquea antes del primer gate (el 9) y el bypass nombra la autorización
    del dev
  • gate 7 (forma única): bloquea, y se omite si el árbol no trae el linter
  • gate 10 (issues de los supuestos): bloquea por la forma, una vez por commit; lo atrasado, o no poder saberlo,
    deja una nota que no dice «aviso» y no bloquea, por ref y solo si el push cambia la tabla; se omite si el árbol
    no trae el verificador
  • envoltura (hooks/pre-push-wrapper): corre el hook del clon principal, también desde un worktree
  • gate 8 (versión publicada, solo hacia refs/heads/main): VERSION contra changelog.d/ y contra el remoto,
    fragmento agregado bajo lo publicado, números y no texto, layout con neb/, push a una URL, y los avisos
    de las comparaciones que no corren (VERSION publicada ausente o mal formada, changelog.d/ sin fragmentos)
  • gate 9 (trailer): sin trailer, fuera del último párrafo, sin valor, las cuatro claves, merges, ref nueva,
    rama atrasada, push sin archivos, tags, otro remoto, git que no entiende el formato, salida de la
    verificación de firma, rev-list que falla

Framework: unittest (stdlib). Árboles temporales; nunca toca la copia de neb ni ~/.claude.
  py -m unittest discover -s hooks/tests -p test_pre_push.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sin_registro  # noqa: E402,F401 — sin el registro real de Windows

HERE = os.path.dirname(os.path.abspath(__file__))
NEB = os.path.abspath(os.path.join(HERE, "..", ".."))
HOOK = os.path.join(NEB, "hooks", "pre-push-changelog")
WRAPPER = os.path.join(NEB, "hooks", "pre-push-wrapper")
sys.path.insert(0, HERE)
from test_neb_root import BASH  # noqa: E402 — bash como lo resuelve Claude Code (Git Bash en Windows)

ZERO = "0" * 40

# Stub de una compuerta de Python: raíz = --root o la del propio script; falla con FAIL_G<n> en la raíz.
STUB_PY = r'''import os, sys
gate = "%s"
root = sys.argv[sys.argv.index("--root") + 1] if "--root" in sys.argv else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.environ["STUB_LOG"], "a", encoding="utf-8") as f:
    f.write("g%%s %%s\n" %% (gate, os.path.abspath(root).replace("\\", "/")))
if os.path.exists(os.path.join(root, "FAIL_G" + gate)):
    sys.stderr.write("stub g%%s falla\n" %% gate)
    sys.exit(1)
'''

# Stub del verificador de issues: anota cada uso por separado (g10 la forma, g10-stale la lista de atrasadas) y falla con
# su propio marcador; --stale imprime lo que traiga STALE_G10 en la raíz.
STUB_ISSUES = r'''import os, sys
root = sys.argv[sys.argv.index("--root") + 1]
gate = "10-stale" if "--stale" in sys.argv else "10"
with open(os.environ["STUB_LOG"], "a", encoding="utf-8") as f:
    f.write("g%s %s\n" % (gate, os.path.abspath(root).replace("\\", "/")))
if os.path.exists(os.path.join(root, "FAIL_G" + gate)):
    print("tabla.md:7\tR9\tstub: mal escrita")
    sys.exit("stub: hallazgos: 1")
if gate == "10-stale" and os.path.exists(os.path.join(root, "STALE_G10")):
    sys.stdout.write(open(os.path.join(root, "STALE_G10"), encoding="utf-8").read())
'''

STUB_SCAN = '''#!/usr/bin/env bash
echo "g2 $1" >> "$STUB_LOG"
[ -e "$1/FAIL_G2" ] && { echo "término vetado"; exit 1; }
exit 0
'''


PLUGIN_JSON = ".claude-plugin/plugin.json"


def fwd(p):
    return p.replace("\\", "/")


def version_files(version, prefix=""):
    """VERSION y plugin.json en el mismo número (la compuerta 5 los quiere iguales)."""
    return {prefix + "VERSION": version + "\n", prefix + PLUGIN_JSON: json.dumps({"version": version}) + "\n"}


def frag(version, prefix=""):
    return {"%schangelog.d/%s.md" % (prefix, version): "## [%s]\n" % version}


# git que no conoce %(trailers:…): devuelve el formato tal cual; lo demás va al git verdadero.
# Entra como función por BASH_ENV: el bash de Git para Windows antepone sus carpetas al PATH.
FAKE_GIT = """git() {
  local a
  for a in "$@"; do
    case "$a" in --format=%\\(trailers*) printf '%s\\n' "${a#--format=}"; return 0 ;; esac
  done
  command git "$@"
}
"""

# git con log.showSignature activo: `git log` antepone la verificación de la firma al formato pedido,
# salvo que la llamada lo apague con -c log.showSignature=false.
FAKE_GIT_FIRMA = """git() {
  local a firma=1 es_log=0
  for a in "$@"; do
    case "$a" in log.showSignature=false) firma=0 ;; log) es_log=1 ;; esac
  done
  if [ "$es_log" = 1 ] && [ "$firma" = 1 ]; then printf 'gpg: Signature made\\n'; fi
  command git "$@"
}
"""

# git cuyo rev-list falla; lo demás va al git verdadero.
FAKE_GIT_SIN_REV_LIST = """git() {
  case "${1:-}" in rev-list) return 1 ;; esac
  command git "$@"
}
"""

# Sin Python: `command -v py` y `command -v python3` fallan; lo demás va al builtin. Entra por BASH_ENV,
# como FAKE_GIT: quitar Python del PATH no basta en el bash de Git para Windows.
SIN_PYTHON = """command() {
  if [ "${1:-}" = "-v" ]; then
    case "${2:-}" in py|python3) return 1 ;; esac
  fi
  builtin command "$@"
}
"""


@unittest.skipUnless(BASH, "requiere bash (Git Bash en Windows)")
class PrePushTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="neb-prepush-")
        self.repo = os.path.join(self.tmp, "repo")
        self.remote = os.path.join(self.tmp, "remote.git")
        self.ws = os.path.join(self.tmp, "ws")
        self.log = os.path.join(self.tmp, "stub.log")
        self.tmpdir = os.path.join(self.tmp, "hooktmp")
        os.makedirs(self.tmpdir)
        os.makedirs(os.path.join(self.ws, "overlay", "scripts"))
        self._write(os.path.join(self.ws, "overlay", "scripts", "scan-forbidden-terms.sh"), STUB_SCAN)
        self.env = dict(os.environ, NEB_WORKSPACE=fwd(self.ws), STUB_LOG=self.log, TMPDIR=fwd(self.tmpdir),
                        GIT_TERMINAL_PROMPT="0")
        for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            self.env.pop(k, None)

        subprocess.run(["git", "init", "-q", "--bare", self.remote], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", self.repo], check=True)
        for k, v in (("user.name", "t"), ("user.email", "t@t"), ("commit.gpgsign", "false"),
                     ("core.autocrlf", "false"), ("core.hooksPath", fwd(os.path.join(self.repo, ".git", "hooks")))):
            self.git("config", k, v)
        self.git("remote", "add", "origin", self.remote)
        files = {
            "general/startup.md": "# arranque\n",
            "bootstrap/assemble-startup.py": STUB_PY % "1",
            "bootstrap/assemble-changelog.py": STUB_PY % "4",
            "bootstrap/neb-bootstrap-context.py": STUB_PY % "6",
            "bootstrap/check-style.py": STUB_PY % "7",
            "bootstrap/check-issue-links.py": STUB_ISSUES,
            "VERSION": "1.0.0\n",
            ".claude-plugin/plugin.json": json.dumps({"version": "1.0.0"}) + "\n",
            "changelog.d/1.0.0.md": "## [1.0.0]\n",
            "CHANGELOG.md": "# Changelog\n",
        }
        self.commit(files, "base")
        self.git("push", "-q", "--no-verify", "-u", "origin", "main")
        shutil.copy(HOOK, os.path.join(self.repo, ".git", "hooks", "pre-push"))
        open(self.log, "w").close()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ── utilidades ────────────────────────────────────────────────────────────
    def _write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)

    def git(self, *args, check=True):
        r = subprocess.run(["git", *args], cwd=self.repo, env=getattr(self, "env", None),
                           capture_output=True, text=True, encoding="utf-8")
        if check and r.returncode:
            raise AssertionError("git %s: %s" % (" ".join(args), r.stderr))
        return r.stdout.strip()

    def wt(self, rel, text=None):
        """Escribe (o borra con text=None) un archivo en la copia, sin commitear."""
        p = os.path.join(self.repo, rel)
        if text is None:
            os.remove(p)
        else:
            self._write(p, text)

    def commit(self, files, msg, fragment=None, trailer="Req: prueba", empty=False):
        """Commitea files ({ruta: texto|None para borrar}) con el trailer dado (None = sin trailer).

        fragment agrega changelog.d/<fragment>.md y lleva VERSION y plugin.json a ese número, salvo que files
        ya traiga uno de los dos (el caso de la compuerta 5, que los desincroniza a propósito)."""
        if fragment:
            files = dict(files, **{"changelog.d/%s.md" % fragment: "## [%s]\n" % fragment})
            if "VERSION" not in files and PLUGIN_JSON not in files:
                files.update(version_files(fragment))
        for rel, text in files.items():
            if text is None:
                self.git("rm", "-q", rel)
            else:
                self.wt(rel, text)
                self.git("add", rel)
        args = ["commit", "-q", "-m", msg]
        if trailer:
            args += ["--trailer", trailer]
        if empty:
            args.append("--allow-empty")
        self.git(*args)
        return self.git("rev-parse", "HEAD")

    def publish(self, refspec="HEAD:refs/heads/main"):
        """Publica sin pasar por el hook (lo que ya estaba en el remoto antes del push que se prueba)."""
        self.git("push", "-q", "--no-verify", "origin", refspec)

    def run_hook(self, lines, remote="origin", url=None):
        # En bytes: en modo texto, Windows convertiría "\n" en "\r\n" (git manda solo LF).
        stdin = "".join("%s\n" % " ".join(l) for l in lines).encode("utf-8")
        r = subprocess.run([BASH, fwd(HOOK), remote, url or fwd(self.remote)], cwd=self.repo, env=self.env,
                           input=stdin, capture_output=True)
        return subprocess.CompletedProcess(r.args, r.returncode, r.stdout.decode("utf-8", "replace"),
                                           r.stderr.decode("utf-8", "replace"))

    def push(self, *args):
        return subprocess.run(["git", "push", *args], cwd=self.repo, env=self.env,
                              capture_output=True, text=True, encoding="utf-8")

    def line(self, sha=None, rref="refs/heads/main", rsha=None):
        sha = sha or self.git("rev-parse", "HEAD")
        rsha = rsha if rsha is not None else self.git("rev-parse", "origin/main")
        return ("HEAD", sha, rref, rsha)

    def logged(self):
        with open(self.log, encoding="utf-8") as f:
            return [l.split(" ", 1) for l in f.read().splitlines()]

    def assertBlocks(self, r, text=None):
        self.assertNotEqual(r.returncode, 0, r.stderr)
        if text:
            self.assertIn(text, r.stderr)

    def assertPasses(self, r):
        self.assertEqual(r.returncode, 0, r.stderr)

    # ── sin Python: bloquea antes del gate 9 y no invita a saltarse el hook sin autorización ──
    def test_sin_python_bloquea_y_el_bypass_nombra_la_autorizacion(self):
        falso = os.path.join(self.tmp, "sin-python.sh")
        self._write(falso, SIN_PYTHON)
        # sin trailer: si el hook siguiera de largo, el gate 9, que no usa Python y corre primero, bloquearía
        # con el prefijo de la ref, que antepone todo fail()
        self.commit({"a.md": "x\n"}, "sin trailer", fragment="1.1.0", trailer=None)
        self.env = dict(self.env, BASH_ENV=fwd(falso))
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "Python no encontrado")
        self.assertIn("Verifica tu instalación. Bypass (requiere autorización explícita del dev): git push --no-verify",
                      r.stderr)
        self.assertNotIn("refs/heads/main @", r.stderr)

    # ── 1 y 2: se valida el commit, no la copia ───────────────────────────────
    def test_commit_sano_copia_sucia_pasa(self):
        self.commit({"a.md": "x\n"}, "sano", fragment="1.1.0")
        for g in ("1", "2", "4", "6", "7", "10"):
            self.wt("FAIL_G%s" % g, "x")
        self.wt("VERSION", "9.9.9\n")
        self.assertPasses(self.run_hook([self.line()]))
        ran = {g for g, _ in self.logged()}
        self.assertEqual(ran, {"g1", "g2", "g4", "g6", "g7", "g10"})

    def test_commit_con_defecto_copia_arreglada_bloquea(self):
        for g, msg in (("1", "arranque ROTA"), ("2", "Términos vetados"), ("4", "CHANGELOG.md desactualizado"),
                       ("6", "no cabe"), ("7", "Forma vetada"), ("10", "falta o está mal escrita")):
            with self.subTest(gate=g):
                self.git("reset", "-q", "--hard", "origin/main")
                self.commit({"FAIL_G%s" % g: "x"}, "defecto %s" % g, fragment="1.1.0")
                self.wt("FAIL_G%s" % g, None)  # la copia «lo arregla» sin commitear
                self.assertBlocks(self.run_hook([self.line()]), msg)
        with self.subTest(gate="5"):
            self.git("reset", "-q", "--hard", "origin/main")
            self.commit({"VERSION": "1.1.0\n"}, "desincronizado", fragment="1.1.0")
            self.wt(".claude-plugin/plugin.json", json.dumps({"version": "1.1.0"}) + "\n")
            self.assertBlocks(self.run_hook([self.line()]), "plugin.json.version")

    def test_gate2_y_6_reciben_el_arbol_extraido_no_la_copia(self):
        self.commit({"a.md": "x\n"}, "sano", fragment="1.1.0")
        self.assertPasses(self.run_hook([self.line()]))
        repo = fwd(os.path.abspath(self.repo))
        for g, root in self.logged():
            self.assertNotEqual(fwd(root).rstrip("/"), repo, g)
            self.assertTrue(fwd(root).rstrip("/").endswith("/tree"), (g, root))

    # ── 3: HEAD separado y otra rama, con git push real ───────────────────────
    def test_head_separado_git_push_real(self):
        self.git("checkout", "-q", "--detach")
        self.commit({"FAIL_G1": "x"}, "defecto", fragment="1.1.0")
        self.assertBlocks(self.push("origin", "HEAD:refs/heads/main"), "arranque ROTA")
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit({"a.md": "x\n"}, "sano", fragment="1.1.0")
        self.assertPasses(self.push("origin", "HEAD:refs/heads/main"))

    def test_push_de_otra_rama_valida_esa_rama_no_head(self):
        self.git("checkout", "-q", "-b", "otra")
        self.commit({"FAIL_G6": "x"}, "defecto en otra", fragment="1.1.0")
        self.git("checkout", "-q", "main")
        self.commit({"a.md": "x\n"}, "sano en main", fragment="1.2.0")
        self.assertBlocks(self.push("origin", "otra"), "refs/heads/otra")
        self.assertPasses(self.push("origin", "main"))

    # ── 4: compuerta 3 ────────────────────────────────────────────────────────
    def test_gate3_fragmento(self):
        self.commit({"a.md": "x\n"}, "normativo sin fragmento")
        self.wt("changelog.d/1.1.0.md", "## [1.1.0]\n")  # solo en la copia: no cuenta
        self.assertBlocks(self.run_hook([self.line()]), "sin fragment")
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit({"a.md": "x\n"}, "normativo con fragmento", fragment="1.1.0")
        self.assertPasses(self.run_hook([self.line()]))

    def test_gate3_solo_changelog_no_exige_fragmento(self):
        self.commit({"CHANGELOG.md": "# Changelog\n\nx\n"}, "solo changelog")
        self.assertPasses(self.run_hook([self.line()]))

    # ── 5 a 10b: rangos y refs ────────────────────────────────────────────────
    def test_ref_nueva_usa_commits_que_el_remoto_no_tiene(self):
        self.commit({"a.md": "x\n"}, "normativo sin fragmento")
        self.assertBlocks(self.run_hook([self.line(rref="refs/heads/nueva", rsha=ZERO)]), "sin fragment")
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit({"a.md": "x\n"}, "con fragmento", fragment="1.1.0")
        self.assertPasses(self.run_hook([self.line(rref="refs/heads/nueva", rsha=ZERO)]))

    def test_ref_nueva_sin_commits_nuevos_no_corre_gates(self):
        self.assertPasses(self.run_hook([self.line(rref="refs/heads/copia", rsha=ZERO)]))
        self.assertEqual(self.logged(), [])

    def test_borrado_y_stdin_vacio_no_corren_gates(self):
        sha = self.git("rev-parse", "HEAD")
        self.assertPasses(self.run_hook([("(delete)", ZERO, "refs/heads/vieja", sha)]))
        self.assertPasses(self.run_hook([]))
        self.assertEqual(self.logged(), [])

    def test_varias_refs_una_con_defecto(self):
        sano = self.commit({"a.md": "x\n"}, "sano", fragment="1.1.0")
        malo = self.commit({"FAIL_G4": "x"}, "defecto", fragment="1.2.0")
        r = self.run_hook([self.line(sha=sano), ("refs/heads/x", malo, "refs/heads/x", ZERO)])
        self.assertBlocks(r, "refs/heads/x @ %s" % malo[:7])

    def test_dos_refs_al_mismo_sha_gate3_por_ref_y_arbol_una_vez(self):
        c = self.commit({"a.md": "x\n"}, "normativo sin fragmento")
        # main ya lo tiene en el remoto (no cambia archivos); la ref nueva sí lo publica
        r = self.run_hook([("refs/heads/main", c, "refs/heads/main", c), ("refs/heads/n", c, "refs/heads/n", ZERO)])
        self.assertBlocks(r, "refs/heads/n")
        self.git("reset", "-q", "--hard", "origin/main")
        c = self.commit({"a.md": "x\n"}, "con fragmento", fragment="1.1.0")
        open(self.log, "w").close()
        r = self.run_hook([("refs/heads/a", c, "refs/heads/a", ZERO), ("refs/heads/b", c, "refs/heads/b", ZERO)])
        self.assertPasses(r)
        self.assertEqual([g for g, _ in self.logged()].count("g1"), 1)

    def test_tag_anotado_se_pela_a_su_commit(self):
        self.commit({"FAIL_G1": "x"}, "defecto", fragment="1.1.0")
        self.git("tag", "-a", "v1.1.0", "-m", "t")
        tag = self.git("rev-parse", "v1.1.0")
        self.assertBlocks(self.run_hook([("refs/tags/v1.1.0", tag, "refs/tags/v1.1.0", ZERO)]), "arranque ROTA")

    def test_remote_sha_desconocido(self):
        self.commit({"a.md": "x\n"}, "normativo sin fragmento")
        r = self.run_hook([self.line(rsha="1234567" + "0" * 33)])
        self.assertBlocks(r, "sin fragment")
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit({"a.md": "x\n"}, "con fragmento", fragment="1.1.0")
        self.assertPasses(self.run_hook([self.line(rsha="1234567" + "0" * 33)]))

    def test_push_a_url_no_toma_toda_la_historia(self):
        # La historia ya trae changelog.d/1.0.0.md: con --remotes=<url> la unión la incluiría y pasaría.
        self.commit({"a.md": "x\n"}, "normativo sin fragmento")
        url = fwd(self.remote)
        self.assertBlocks(self.run_hook([self.line(rref="refs/heads/n", rsha=ZERO)], remote=url, url=url),
                          "sin fragment")

    # ── 11: higiene ───────────────────────────────────────────────────────────
    def test_temporal_borrado_y_copia_intacta(self):
        self.wt("sucio.md", "x\n")
        self.git("add", "sucio.md")
        estado = self.git("status", "--porcelain")
        with open(os.path.join(self.repo, ".git", "index"), "rb") as f:
            indice = f.read()
        a = self.commit_tree_only({"a.md": "x\n", "changelog.d/1.1.0.md": "## [1.1.0]\n"})
        b = self.commit_tree_only({"FAIL_G6": "x", "changelog.d/1.2.0.md": "## [1.2.0]\n"})
        self.assertPasses(self.run_hook([("refs/heads/a", a, "refs/heads/a", ZERO)]))
        self.assertBlocks(self.run_hook([("refs/heads/a", a, "refs/heads/a", ZERO),
                                         ("refs/heads/b", b, "refs/heads/b", ZERO)]))
        self.assertEqual(os.listdir(self.tmpdir), [])
        self.assertEqual(self.git("status", "--porcelain"), estado)
        with open(os.path.join(self.repo, ".git", "index"), "rb") as f:
            self.assertEqual(f.read(), indice)

    # ── 12: gate 7 sin linter en el árbol ─────────────────────────────────────
    def test_gate7_se_omite_si_el_arbol_no_trae_el_linter(self):
        self.commit({"bootstrap/check-style.py": None, "FAIL_G7": "x"}, "árbol sin linter", fragment="1.1.0")
        self.assertPasses(self.run_hook([self.line()]))
        self.assertNotIn("g7", {g for g, _ in self.logged()})

    # ── 12b: gate 10, issues de los supuestos de plataforma ───────────────────
    TABLA = "methodology/platform-assumptions.md"
    ATRASADAS = "R9\t2027-01-01\t103 riesgo\nR31\t2027-01-01\t105 pedido\n"

    def notas(self, r):
        return [l for l in r.stderr.splitlines() if "[pre-push]" in l]

    def test_gate10_dice_que_linea_y_que_corregir(self):
        self.commit({"FAIL_G10": "x"}, "defecto", fragment="1.1.0")
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "tabla.md:7\tR9\tstub: mal escrita")
        self.assertIn("stub: hallazgos: 1", r.stderr)
        self.assertIn("Lista completa: py bootstrap/check-issue-links.py", r.stderr)

    def test_gate10_lo_atrasado_deja_una_nota_y_no_bloquea(self):
        self.commit({self.TABLA: "x\n", "STALE_G10": self.ATRASADAS}, "cambia la tabla", fragment="1.1.0")
        r = self.run_hook([self.line()])
        self.assertPasses(r)
        self.assertEqual(len(self.notas(r)), 1, r.stderr)
        self.assertRegex(self.notas(r)[0], r"^\[pre-push\] nota: refs/heads/main @ \w+: .* de su supuesto: R9 R31\. Qué toca: ")
        self.assertNotIn("aviso", r.stderr)  # con esa palabra, la adecuación a la plataforma no publica

    def test_gate10_sin_nota_si_el_push_no_cambia_la_tabla_o_no_hay_atrasadas(self):
        for nombre, archivos, corrio in (
                ("el push no cambia la tabla", {"STALE_G10": self.ATRASADAS, "otra/" + self.TABLA: "x\n"}, False),
                ("no hay atrasadas", {self.TABLA: "x\n"}, True)):
            with self.subTest(nombre):
                self.git("reset", "-q", "--hard", "origin/main")
                open(self.log, "w").close()
                self.commit(archivos, nombre, fragment="1.1.0")
                r = self.run_hook([self.line()])
                self.assertPasses(r)
                self.assertEqual((self.notas(r), "g10-stale" in {g for g, _ in self.logged()}), ([], corrio))

    def test_gate10_no_poder_listar_las_atrasadas_deja_su_nota_y_no_bloquea(self):
        self.commit({self.TABLA: "x\n", "FAIL_G10-stale": "x"}, "la lista falla", fragment="1.1.0")
        r = self.run_hook([self.line()])
        self.assertPasses(r)
        self.assertEqual(len(self.notas(r)), 1, r.stderr)
        self.assertRegex(self.notas(r)[0], r"^\[pre-push\] nota: refs/heads/main @ \w+: no se pudo saber")
        self.assertNotIn("aviso", r.stderr)

    def test_gate10_la_forma_una_vez_por_commit_y_la_nota_por_ref(self):
        c = self.commit({self.TABLA: "x\n", "STALE_G10": self.ATRASADAS}, "cambia la tabla", fragment="1.1.0")
        r = self.run_hook([("refs/heads/a", c, "refs/heads/a", ZERO), ("refs/heads/b", c, "refs/heads/b", ZERO)])
        self.assertPasses(r)
        corridas = [g for g, _ in self.logged()]
        self.assertEqual((corridas.count("g10"), corridas.count("g10-stale")), (1, 2))
        self.assertEqual([re.search(r"refs/heads/(\w)", n).group(1) for n in self.notas(r)], ["a", "b"])

    def test_gate10_se_omite_si_el_arbol_no_trae_el_verificador(self):
        self.commit({"bootstrap/check-issue-links.py": None, self.TABLA: "x\n", "FAIL_G10": "x", "FAIL_G10-stale": "x"},
                    "árbol sin verificador", fragment="1.1.0")
        r = self.run_hook([self.line()])
        self.assertPasses(r)
        self.assertEqual((self.notas(r), {g for g, _ in self.logged()} & {"g10", "g10-stale"}), ([], set()))

    # ── 13: envoltura instalada en lugar de la copia del hook ─────────────────
    def install_wrapper(self, with_hook=True):
        shutil.copy(WRAPPER, os.path.join(self.repo, ".git", "hooks", "pre-push"))
        if with_hook:
            os.makedirs(os.path.join(self.repo, "hooks"), exist_ok=True)
            shutil.copy(HOOK, os.path.join(self.repo, "hooks", "pre-push-changelog"))

    def test_envoltura_corre_el_hook_del_clon_con_stdin_y_argumentos(self):
        self.install_wrapper()
        self.commit({"FAIL_G7": "x"}, "defecto", fragment="1.1.0")
        r = self.push("origin", "main")
        self.assertBlocks(r, "Forma vetada")
        self.assertIn("[pre-push] hook: ", r.stderr)
        self.assertIn("refs/heads/main @ ", r.stderr)  # la ref llegó por la entrada estándar
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit({"a.md": "x\n"}, "sano", fragment="1.1.0")
        self.assertPasses(self.push("origin", "main"))

    def test_envoltura_desde_un_worktree_corre_el_hook_del_clon_principal(self):
        self.install_wrapper()
        wt = os.path.join(self.tmp, "wt")
        self.git("worktree", "add", "-q", "-b", "otra", fwd(wt))
        run = lambda *a: subprocess.run(["git", *a], cwd=wt, env=self.env, capture_output=True, text=True,
                                        encoding="utf-8")
        self._write(os.path.join(wt, "FAIL_G1"), "x")
        self._write(os.path.join(wt, "changelog.d", "1.1.0.md"), "## [1.1.0]\n")
        self.assertEqual(run("add", "FAIL_G1", "changelog.d/1.1.0.md").returncode, 0)
        self.assertEqual(run("commit", "-q", "-m", "defecto en el worktree", "--trailer", "Req: prueba").returncode, 0)
        r = run("push", "origin", "otra")
        self.assertBlocks(r, "arranque ROTA")
        # La ruta sale en la forma del shell (en Git Bash, /tmp/...): se compara por su cola.
        self.assertIn("/repo/hooks/pre-push-changelog", fwd(r.stderr))
        self.assertNotIn("/wt/hooks/", fwd(r.stderr))

    def test_envoltura_sin_hook_en_el_clon_avisa_y_no_bloquea(self):
        self.install_wrapper(with_hook=False)
        self.commit({"FAIL_G1": "x"}, "defecto", fragment="1.1.0")
        r = self.push("origin", "main")
        self.assertPasses(r)
        self.assertIn("sin gates", r.stderr)

    def commit_tree_only(self, files):
        """Crea un commit hijo de origin/main sin tocar la copia ni el índice (hash-object + mktree)."""
        base = self.git("rev-parse", "origin/main")
        idx = os.path.join(self.tmp, "idx-%d" % len(os.listdir(self.tmp)))
        env = dict(self.env, GIT_INDEX_FILE=idx)
        run = lambda *a, **k: subprocess.run(["git", *a], cwd=self.repo, env=env, capture_output=True, text=True,
                                             check=True, **k).stdout.strip()
        run("read-tree", base)
        for rel, text in files.items():
            blob = run("hash-object", "-w", "--stdin", input=text)
            run("update-index", "--add", "--cacheinfo", "100644,%s,%s" % (blob, rel))
        tree = run("write-tree")
        return run("commit-tree", tree, "-p", base, "-m", "aislado", "-m", "Req: prueba")

    # ── 14: compuerta 8, versión publicada (solo hacia refs/heads/main) ───────
    def test_gate8_version_que_no_es_el_fragmento_mas_alto_bloquea(self):
        self.commit(dict({"a.md": "x\n"}, **version_files("1.1.0"), **frag("1.1.0"), **frag("1.2.0")), "atrasada")
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "VERSION (1.1.0) no es el fragmento más alto de changelog.d/ (1.2.0)")
        self.assertIn("sube VERSION y plugin.json", r.stderr)  # el caso del bump que faltó, no solo la colisión

    def test_gate8_version_que_no_es_x_y_z_bloquea(self):
        self.commit(dict({"a.md": "x\n"}, **version_files("1.1"), **frag("1.1.0")), "mal formada")
        self.assertBlocks(self.run_hook([self.line()]), "VERSION no es X.Y.Z")

    def _remoto_en(self, version):
        """El remoto avanza a `version` por fuera del hook; devuelve ese commit (conocido localmente)."""
        sha = self.commit({"b.md": "x\n"}, "publicado %s" % version, fragment=version)
        self.publish()
        return sha

    def test_gate8_version_menor_que_la_publicada_bloquea_solo_hacia_main(self):
        base = self.git("rev-parse", "HEAD")
        publicado = self._remoto_en("1.2.0")
        self.git("reset", "-q", "--hard", base)
        self.commit({"a.md": "x\n"}, "rama sin actualizar", fragment="1.1.0")
        r = self.run_hook([self.line(rsha=publicado)])
        self.assertBlocks(r, "VERSION (1.1.0) es menor que la publicada (1.2.0)")
        self.assertIn("actualiza la rama con la principal", r.stderr)  # la salida de una rama atrasada
        # (regresión) la misma publicación hacia otra rama no pasa por la compuerta 8
        self.assertPasses(self.run_hook([self.line(rref="refs/heads/otra", rsha=publicado)]))

    def test_gate8_fragmento_agregado_bajo_la_version_publicada_bloquea(self):
        self._remoto_en("1.2.0")
        self.commit(dict({"a.md": "x\n"}, **version_files("1.3.0"), **frag("1.1.0"), **frag("1.3.0")), "renumeró solo VERSION")
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "changelog.d/1.1.0.md no supera la versión publicada (1.2.0)")
        self.assertNotIn("1.3.0.md no supera", r.stderr)
        self.assertNotIn("no es el fragmento más alto", r.stderr)
        self.assertNotIn("es menor que la publicada", r.stderr)

    def test_gate8_fragmento_en_una_subcarpeta_no_cuenta(self):
        self._remoto_en("1.2.0")
        self.commit({"a.md": "x\n", "changelog.d/archivo/1.1.0.md": "## [1.1.0]\n"}, "sano", fragment="1.3.0")
        self.assertPasses(self.run_hook([self.line()]))

    def test_gate8_sin_version_en_un_lado_avisa(self):
        # sin VERSION publicada: avisa y compara solo con changelog.d/
        self.commit({"VERSION": None}, "el remoto pierde VERSION")
        self.publish()
        self.commit({"a.md": "x\n"}, "sano", fragment="1.1.0")
        r = self.run_hook([self.line()])
        self.assertPasses(r)
        self.assertIn("sin VERSION en lo publicado — el gate 8 solo compara VERSION con changelog.d/", r.stderr)
        self.commit(dict(version_files("1.1.0"), **frag("1.2.0")), "atrasada")
        self.assertBlocks(self.run_hook([self.line()]), "no es el fragmento más alto")
        # sin VERSION en lo que se publica: avisa y no corre
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit({"research/nota.md": "x\n"}, "sigue sin VERSION")
        r = self.run_hook([self.line()])
        self.assertPasses(r)
        self.assertIn("sin VERSION en el árbol que se publica — gate 8 omitido", r.stderr)

    def test_gate8_version_publicada_que_no_es_x_y_z_avisa(self):
        self.commit(version_files("1.0"), "el remoto trae una VERSION mal formada")
        self.publish()
        self.commit({"a.md": "x\n"}, "sano", fragment="1.1.0")
        r = self.run_hook([self.line()])
        self.assertPasses(r)
        self.assertIn("la VERSION publicada (1.0) no es X.Y.Z — el gate 8 solo compara VERSION con changelog.d/",
                      r.stderr)

    def test_gate8_sin_fragmentos_avisa(self):
        self.commit({"changelog.d/1.0.0.md": None, "changelog.d/notas.md": "x\n"}, "sin fragmentos X.Y.Z")
        r = self.run_hook([self.line()])
        self.assertPasses(r)
        self.assertIn("changelog.d/ no trae fragmentos X.Y.Z — el gate 8 no compara VERSION con changelog.d/",
                      r.stderr)

    def test_gate8_sin_version_nueva_pasa(self):
        # (regresión) un push sin fragmento nuevo deja VERSION igual a la publicada
        self.commit({"research/nota.md": "x\n"}, "solo research")
        self.assertPasses(self.run_hook([self.line()]))

    def test_gate8_remote_sha_desconocido_compara_solo_con_changelog_d(self):
        desconocido = "1234567" + "0" * 33
        self.commit({"a.md": "x\n"}, "sano", fragment="1.1.0")
        r = self.run_hook([self.line(rsha=desconocido)])
        self.assertPasses(r)
        self.assertIn("remote sha desconocido — el gate 8 solo compara VERSION con changelog.d/", r.stderr)
        self.commit(dict(version_files("1.1.0"), **frag("1.2.0")), "atrasada")
        self.assertBlocks(self.run_hook([self.line(rsha=desconocido)]), "no es el fragmento más alto")

    def test_gate8_compara_numeros_no_texto(self):
        self._remoto_en("1.9.0")
        self.commit({"a.md": "x\n"}, "siguiente", fragment="1.10.0")
        self.assertPasses(self.run_hook([self.line()]))  # como texto, "1.10.0" < "1.9.0"
        self.publish()
        self.commit(dict({"c.md": "x\n"}, **frag("1.9.5")), "fragmento intermedio")
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "changelog.d/1.9.5.md no supera la versión publicada (1.10.0)")
        self.assertNotIn("no es el fragmento más alto", r.stderr)  # como texto, el más alto sería 1.9.5

    def test_gate8_layout_con_neb_como_subcarpeta(self):
        neb = {"neb/" + k: v for k, v in {
            "general/startup.md": "# arranque\n",
            "bootstrap/assemble-startup.py": STUB_PY % "1",
            "bootstrap/assemble-changelog.py": STUB_PY % "4",
            "bootstrap/neb-bootstrap-context.py": STUB_PY % "6",
            "bootstrap/check-style.py": STUB_PY % "7",
            "bootstrap/check-issue-links.py": STUB_ISSUES,
            "CHANGELOG.md": "# Changelog\n",
        }.items()}
        neb.update(version_files("1.2.0", "neb/"))
        neb.update(frag("1.0.0", "neb/"))
        neb.update(frag("1.2.0", "neb/"))
        self.commit(neb, "layout con neb/")
        self.publish()
        self.commit(dict(version_files("1.1.0", "neb/"), **frag("1.1.0", "neb/")), "versión menor")
        self.assertBlocks(self.run_hook([self.line()]), "VERSION (1.1.0) es menor que la publicada (1.2.0)")
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit(dict(version_files("1.3.0", "neb/"), **frag("1.1.0", "neb/"), **frag("1.3.0", "neb/")), "fragmento bajo")
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "changelog.d/1.1.0.md no supera la versión publicada (1.2.0)")
        self.assertNotIn("es menor que la publicada", r.stderr)
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit(dict(version_files("1.3.0", "neb/"), **frag("1.3.0", "neb/")), "sano")
        self.assertPasses(self.run_hook([self.line()]))
        # y el gate 10 encuentra la tabla bajo neb/
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit({"neb/" + self.TABLA: "x\n", "neb/STALE_G10": self.ATRASADAS, **version_files("1.3.0", "neb/"), **frag("1.3.0", "neb/")}, "tabla")
        r = self.run_hook([self.line()])
        self.assertPasses(r)
        self.assertEqual(["R9 R31" in n for n in self.notas(r)], [True], r.stderr)

    def test_gate8_push_a_una_url(self):
        url = fwd(self.remote)
        self._remoto_en("1.2.0")
        self.commit(dict(version_files("1.3.0"), **frag("1.1.0"), **frag("1.3.0")), "fragmento bajo")
        self.assertBlocks(self.run_hook([self.line()], remote=url, url=url), "changelog.d/1.1.0.md no supera")
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit({"a.md": "x\n"}, "sano", fragment="1.3.0")
        self.assertPasses(self.run_hook([self.line()], remote=url, url=url))

    # ── 15: compuerta 9, trailer de cada commit publicado ─────────────────────
    def test_gate9_commit_sin_trailer_bloquea_y_lo_lista(self):
        c = self.commit({"a.md": "x\n"}, "sin trailer", fragment="1.1.0", trailer=None)
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "1 commit(s) sin trailer legible")
        self.assertIn("%s sin trailer" % c[:7], r.stderr)
        self.assertNotIn("fuera del último párrafo", r.stderr)
        self.assertEqual(self.logged(), [])  # corre antes de extraer el árbol

    def test_gate9_linea_fuera_del_ultimo_parrafo_bloquea_y_lo_dice(self):
        msg = "defecto del 22-dic\n\nReq: prueba\n\nCo-Authored-By: A <a@b.c>"
        self.commit({"a.md": "x\n"}, msg, fragment="1.1.0", trailer=None)
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "fuera del último párrafo")
        self.assertIn("git no la lee como trailer", r.stderr)

    def test_gate9_linea_mezclada_con_prosa_bloquea_y_lo_dice(self):
        # en el último párrafo, pero con una línea que no es trailer: git tampoco la lee
        self.commit({"a.md": "x\n"}, "mezclada\n\nUna línea de prosa.\nReq: prueba", fragment="1.1.0", trailer=None)
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "git no la lee como trailer")
        self.assertIn("mezclada con prosa", r.stderr)

    def test_gate9_las_cuatro_claves_pasan(self):
        for trailer in ("Req: algo", "Confirmacion-autonoma: plan", "Memoria-equipo: alguien", "Sin-req: PR #7"):
            with self.subTest(trailer=trailer):
                self.git("reset", "-q", "--hard", "origin/main")
                self.commit({"a.md": "x\n"}, "con trailer", fragment="1.1.0", trailer=trailer)
                self.assertPasses(self.run_hook([self.line()]))
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit({"a.md": "x\n"}, "otra clave", fragment="1.1.0", trailer="Co-Authored-By: A <a@b.c>")
        self.assertBlocks(self.run_hook([self.line()]), "sin trailer legible")

    def test_gate9_trailer_sin_valor_bloquea(self):
        self.commit({"a.md": "x\n"}, "exención vacía\n\nSin-req:", fragment="1.1.0", trailer=None)
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "el trailer está, sin valor")
        self.assertNotIn("fuera del último párrafo", r.stderr)

    def test_gate9_juzga_cada_commit_no_solo_el_ultimo(self):
        primero = self.commit({"a.md": "x\n"}, "primero sin trailer", fragment="1.1.0", trailer=None)
        ultimo = self.commit({"research/n.md": "x\n"}, "último con trailer")
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "%s primero sin trailer" % primero[:7])
        self.assertNotIn(ultimo[:7] + " último", r.stderr)

    def test_gate9_lista_cinco_y_cuenta_el_resto(self):
        for i in range(7):
            self.commit({"research/n%d.md" % i: "x\n"}, "c%d" % i, trailer=None)
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "7 commit(s) sin trailer legible")
        self.assertIn("… y 2 más", r.stderr)
        self.assertEqual(len(re.findall(r"(?m)^\s+[0-9a-f]{7,} c\d$", r.stderr)), 5)

    def test_gate9_merge_sin_trailer_pasa(self):
        # (regresión) un merge no se juzga; sus padres sí
        self.git("checkout", "-q", "-b", "otra")
        self.commit({"a.md": "x\n"}, "en otra", fragment="1.1.0")
        self.git("checkout", "-q", "main")
        self.commit({"research/n.md": "x\n"}, "en main")
        self.git("merge", "-q", "--no-ff", "-m", "merge de otra", "otra")
        self.assertPasses(self.run_hook([self.line()]))

    def test_gate9_ref_nueva_juzga_solo_lo_que_el_remoto_no_tiene(self):
        self.commit({"a.md": "x\n"}, "viejo sin trailer", fragment="1.1.0", trailer=None)
        self.publish()
        self.assertPasses(self.run_hook([self.line(rref="refs/heads/nueva", rsha=ZERO)]))
        self.commit({"research/n.md": "x\n"}, "nuevo con trailer")
        self.assertPasses(self.run_hook([self.line(rref="refs/heads/nueva", rsha=ZERO)]))
        nuevo = self.commit({"research/m.md": "x\n"}, "nuevo sin trailer", trailer=None)
        r = self.run_hook([self.line(rref="refs/heads/nueva", rsha=ZERO)])
        self.assertBlocks(r, "1 commit(s) sin trailer legible")
        self.assertIn(nuevo[:7], r.stderr)

    def test_gate9_otro_remoto_no_juzga_lo_que_ya_tiene_origin(self):
        espejo = os.path.join(self.tmp, "espejo.git")
        subprocess.run(["git", "init", "-q", "--bare", espejo], check=True)
        self.git("remote", "add", "espejo", espejo)
        self.commit({"a.md": "x\n"}, "viejo sin trailer", fragment="1.1.0", trailer=None)
        self.publish()  # origin ya lo tiene; espejo no tiene nada
        linea = lambda: [self.line(rsha=ZERO)]
        self.assertPasses(self.run_hook(linea(), remote="espejo", url=fwd(espejo)))
        nuevo = self.commit({"research/n.md": "x\n"}, "nuevo sin trailer", trailer=None)
        r = self.run_hook(linea(), remote="espejo", url=fwd(espejo))
        self.assertBlocks(r, "1 commit(s) sin trailer legible")
        self.assertIn(nuevo[:7], r.stderr)

    def test_gate9_git_que_no_entiende_el_formato_bloquea(self):
        # un git viejo devuelve el formato tal cual: sin esta guarda, ese texto contaría como valor
        falso = os.path.join(self.tmp, "git-viejo.sh")
        self._write(falso, FAKE_GIT)
        self.commit({"a.md": "x\n"}, "sin trailer", fragment="1.1.0", trailer=None)
        self.env = dict(self.env, BASH_ENV=fwd(falso))
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "no entiende el formato %(trailers")
        self.assertNotIn("sin trailer legible", r.stderr)

    def test_gate9_salida_de_firma_no_cuenta_como_trailer(self):
        # sin apagar log.showSignature, la línea de gpg contaría como valor del trailer y el commit pasaría
        falso = os.path.join(self.tmp, "git-firma.sh")
        self._write(falso, FAKE_GIT_FIRMA)
        c = self.commit({"a.md": "x\n"}, "sin trailer", fragment="1.1.0", trailer=None)
        self.env = dict(self.env, BASH_ENV=fwd(falso))
        r = self.run_hook([self.line()])
        self.assertBlocks(r, "1 commit(s) sin trailer legible")
        self.assertIn("%s sin trailer" % c[:7], r.stderr)
        self.assertNotIn("gpg:", r.stderr)

    def test_salida_de_firma_no_cuenta_como_archivo_publicado(self):
        # ref nueva: los archivos salen de `git log --name-only`; sin apagar log.showSignature, la línea de
        # gpg contaría como un archivo normativo y la compuerta del fragmento bloquearía este push
        falso = os.path.join(self.tmp, "git-firma.sh")
        self._write(falso, FAKE_GIT_FIRMA)
        self.commit({"CHANGELOG.md": "# Changelog\n\nx\n"}, "solo changelog")
        self.env = dict(self.env, BASH_ENV=fwd(falso))
        r = self.run_hook([self.line(rref="refs/heads/nueva", rsha=ZERO)])
        self.assertPasses(r)
        self.assertNotIn("gpg:", r.stderr)

    def test_gate9_rev_list_que_falla_bloquea_y_lo_dice(self):
        # (regresión) si no se puede calcular qué commits publica la ref, el gate bloquea con su mensaje
        falso = os.path.join(self.tmp, "git-sin-rev-list.sh")
        self._write(falso, FAKE_GIT_SIN_REV_LIST)
        self.commit({"a.md": "x\n"}, "sano", fragment="1.1.0")
        self.env = dict(self.env, BASH_ENV=fwd(falso))
        self.assertBlocks(self.run_hook([self.line()]), "git rev-list falló")

    def test_gate9_rama_atrasada_que_recibe_un_merge_de_main(self):
        self.publish("HEAD:refs/heads/otra")
        self.git("fetch", "-q", "origin")
        self.commit({"a.md": "x\n"}, "viejo de main sin trailer", fragment="1.1.0", trailer=None)
        self.publish()
        self.git("checkout", "-q", "-b", "otra", "origin/otra")
        self.commit({"research/o.md": "x\n"}, "en otra")
        self.git("merge", "-q", "--no-ff", "-m", "merge de main", "main")
        r = self.run_hook([self.line(rref="refs/heads/otra", rsha=self.git("rev-parse", "origin/otra"))])
        self.assertPasses(r)

    def test_gate9_push_que_no_cambia_archivos(self):
        self.commit({}, "vacío sin trailer", trailer=None, empty=True)
        self.assertBlocks(self.run_hook([self.line()]), "sin trailer legible")
        self.assertEqual(self.logged(), [])
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit({}, "vacío con trailer", empty=True)
        self.assertPasses(self.run_hook([self.line()]))
        self.assertEqual(self.logged(), [])  # sin archivos, solo corre la compuerta 9

    def test_gate9_tag_y_la_compuerta_8_no_corre_en_tags(self):
        tag = lambda: [("refs/tags/v", self.git("rev-parse", "HEAD"), "refs/tags/v", ZERO)]
        self.commit({"a.md": "x\n"}, "publicado sin trailer", fragment="1.1.0", trailer=None)
        self.publish()
        self.assertPasses(self.run_hook(tag()))  # el remoto ya lo tiene
        # VERSION atrasada: hacia main la compuerta 8 bloquearía; hacia un tag no corre
        self.commit(dict({"c.md": "x\n"}, **frag("1.2.0")), "versión atrasada")
        self.assertBlocks(self.run_hook([self.line()]), "no es el fragmento más alto")
        self.assertPasses(self.run_hook(tag()))
        self.commit({"research/n.md": "x\n"}, "nuevo sin trailer", trailer=None)
        self.assertBlocks(self.run_hook(tag()), "sin trailer legible")


if __name__ == "__main__":
    unittest.main()
