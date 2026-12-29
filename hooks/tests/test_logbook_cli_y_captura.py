#!/usr/bin/env python3
"""test_logbook_cli_y_captura.py — CLI en UTF-8 y captura real del work y de su sesión.

  • `logbook.py list` no queda vacío con stdout en cp1252 (caracteres fuera de la página).
  • _upsert_req refresca repo_path con el «Path del proyecto» vigente; vacío conserva el anterior.
  • La captura (logbook.main) registra el work del REQ activo y la fila de su sesión (ruta y cursor).
  • La sesión, el transcript, la rama y el commit del work de un REQ los escribe solo la sesión que editó su
    Change MD o su active_*.md, o la que el work ya tiene; la rama y el commit, además, solo desde el repo del REQ.
    La captura no escribe antes de terminar git.

Framework: unittest (stdlib). DBs, repos y home temporales; nunca toca ~/.claude ni la red.
  py -m unittest tests.test_logbook_cli_y_captura
"""
import io
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "lib")
NEB_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, LIB)

import _entorno  # quita NEB_DATA: la base de prueba es la del home temporal (<home>/.neb/neb.db)
import _db_shared
import logbook
import req_link

SCHEMA = os.path.join(HERE, "..", "logbook-schema.sql")

# git sin nada del dev: con una de estas en el entorno (la suite lanzada desde un hook de git), `git -C` operaría
# sobre ese repo; y su configuración global puede exigir firma o correr sus hooks.
_GIT_VARS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")
_ENV_PATCH = mock.patch.dict(os.environ)


def setUpModule():
    _ENV_PATCH.start()
    for k in _GIT_VARS:
        os.environ.pop(k, None)
    os.environ.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


def tearDownModule():
    _ENV_PATCH.stop()


def _jsonl(path, cwd, turns=1):
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps({"type": "file-history-snapshot", "snapshot": {}}) + "\n")
        for i in range(turns):
            f.write(json.dumps({"type": "user", "cwd": cwd, "message": {"content": f"hola {i}"}}) + "\n")
    return path


def _user(sid):
    return {"type": "user", "sessionId": sid, "message": {"content": "hola"}}


def _edit(path, sid, tool="Edit", **claves):
    """Línea `assistant` con un tool_use sobre `path`; `sid` None la deja sin `sessionId`."""
    linea = {"type": "assistant", "sessionId": sid, **claves,
             "message": {"content": [{"type": "tool_use", "name": tool, "input": {"file_path": path}}]}}
    if sid is None:
        del linea["sessionId"]
    return linea


def _add_req(con, project, repo_path, session_id, transcript_path=None):
    return logbook._upsert_req(con, project, "req-" + project, "maq", "En progreso", "main", "abc",
                               repo_path, "", "{}", session_id, transcript_path)


class TestCliUtf8(unittest.TestCase):

    def test_list_survives_cp1252_stdout(self):
        home = tempfile.mkdtemp(prefix="neb-test-cli-")
        os.makedirs(os.path.join(home, ".claude"))
        os.makedirs(os.path.join(home, ".neb"))
        con = _db_shared._connect(_db_shared.resolve_db_path(home), SCHEMA)
        _add_req(con, "proj→uno", "", "s1")
        con.commit()
        con.close()

        env = {k: v for k, v in os.environ.items()
               if not k.startswith("NEB_") and k not in ("PYTHONUTF8", "CLAUDE_PLUGIN_ROOT")}
        env.update(HOME=home, USERPROFILE=home, NEB_HOME=NEB_ROOT, PYTHONIOENCODING="cp1252")
        r = subprocess.run([sys.executable, os.path.join(LIB, "logbook.py"), "list"],
                           capture_output=True, env=env, timeout=60)
        self.assertEqual(r.returncode, 0)
        self.assertNotEqual(r.stdout.strip(), b"", f"stdout vacío; stderr={r.stderr!r}")
        self.assertIn("proj→uno", r.stdout.decode("utf-8"))


class _Base(unittest.TestCase):

    def setUp(self):
        self.base = tempfile.mkdtemp(prefix="neb-test-captura-")
        self.repo = os.path.join(self.base, "repo")
        self.otro = os.path.join(self.base, "otro")
        os.makedirs(self.repo)
        os.makedirs(self.otro)
        self.home = os.path.join(self.base, "home")
        os.makedirs(os.path.join(self.home, ".claude"))
        os.makedirs(os.path.join(self.home, ".neb"))
        self.con = _db_shared._connect(_db_shared.resolve_db_path(self.home), SCHEMA)
        self.addCleanup(self.con.close)

    def _row(self, sql, *args):
        return self.con.execute(sql, args).fetchone()


class TestUpsertReq(_Base):

    def test_upsert_req_refreshes_repo_path(self):
        wid = _add_req(self.con, "wt", self.otro, "s1")
        _add_req(self.con, "wt", self.repo, "s2")       # el REQ pasa a otro checkout
        _add_req(self.con, "wt", "", "s3")              # memoria sin ruta: conserva la vigente
        self.con.commit()
        self.assertEqual(self._row("SELECT repo_path, claude_session_id FROM work WHERE id=?", wid),
                         (self.repo, "s3"))
        self.assertEqual(self._row("SELECT count(*) FROM work")[0], 1)


class TestCapturaReal(_Base):

    def test_captura_real_registra_el_work_y_la_sesion_con_su_cursor(self):
        mem = os.path.join(self.home, ".claude", "projects", _db_shared.encode_cwd(self.repo), "memory")
        os.makedirs(mem)
        active = os.path.join(mem, "active_p_con.md")
        with open(active, "w", encoding="utf-8") as fh:
            fh.write(f"- **Nombre:** con\n- **Path del proyecto:** {self.repo}\n- **Estado:** En progreso\n")
        t = _jsonl(os.path.join(self.base, "S.jsonl"), self.repo)
        with open(t, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(_edit(active, "S", "Write")) + "\n")
        argv = ["logbook.py", "S", self.repo, t, "Stop", NEB_ROOT, self.home]
        with mock.patch.object(sys, "argv", argv):
            logbook.main()
        self.assertEqual(self._row("SELECT mode, req_slug, req_state, repo_path, claude_session_id, transcript_path "
                                   "FROM work"),
                         ("req", "con", "En progreso", self.repo, "S", t))
        self.assertEqual(self._row("SELECT transcript_path, read_byte FROM session_sync WHERE session_id='S'"),
                         (t, os.path.getsize(t)))


CHANGE = "C:\\r\\changes\\2026-12-23-con.md"
VACIOS = (None, None, None, None)


class TestPunterosDelReq(_Base):
    """Varias sesiones capturan en el mismo directorio de memoria; cada captura trae rama y commit propios, y las
    líneas de cada transcript, el `sessionId` de su sesión. Git va simulado, con el cwd siempre en el repo del REQ; el
    cwd de otro repo, en TestRamaDelRepoDelReq."""

    def setUp(self):
        super().setUp()
        self.mem = os.path.join(self.home, ".claude", "projects", _db_shared.encode_cwd(self.repo), "memory")
        os.makedirs(self.mem)
        self.active = self._memoria("active_p_con.md", "con")
        self.capturas = 0

    def _memoria(self, fname, nombre, estado="En progreso", draft="", antes=""):
        path = os.path.join(self.mem, fname)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(f"{antes}- **Nombre:** {nombre}\n- **Path del proyecto:** {self.repo}\n"
                     f"- **Draft changes MD:** {draft}\n- **Estado:** {estado}\n")
        return path

    def _capturar(self, sid, *lineas, evento="Stop", cwd=None, carpeta=None):
        """Agrega `lineas` al transcript de `sid` (sin líneas no lo crea) y captura. `carpeta` es la del transcript.
        Devuelve los punteros de esta captura: (sesión, transcript, rama, commit)."""
        self.capturas += 1
        t = os.path.join(carpeta or self.base, sid + ".jsonl")
        if lineas:
            with open(t, "a", encoding="utf-8") as fh:
                fh.writelines(json.dumps(linea) + "\n" for linea in lineas)
        git = (f"rama-{self.capturas}", f"c{self.capturas}")
        argv = ["logbook.py", sid, cwd or self.repo, t, evento, NEB_ROOT, self.home]
        with mock.patch.object(sys, "argv", argv), mock.patch.object(logbook, "_git_info", lambda cwd: git), \
                mock.patch.object(logbook, "_git", lambda cwd, *args: ""), \
                mock.patch.object(logbook, "_project_id", lambda path: "repo"):
            logbook.main()
        return (sid, t, *git)

    def _punteros(self, slug="con"):
        return self._row("SELECT claude_session_id, transcript_path, branch, head_commit FROM work "
                         "WHERE mode='req' AND req_slug=?", slug)

    def test_critico_los_punteros_son_de_la_ultima_sesion_que_edito_el_req(self):
        a = self._capturar("A", _user("A"), _edit(self.active, "A"))
        self.assertEqual(self._punteros(), a)

        self._memoria("active_p_con.md", "con", estado="En validación")
        self._capturar("B", _user("B"))                                     # sin toques: refresca solo el estado
        self.assertEqual(self._punteros(), a)
        self.assertEqual(self._row("SELECT req_state FROM work")[0], "En validación")
        self.assertEqual(self._row("SELECT count(*) FROM work")[0], 1, "B no deja work exploratorio")
        self.assertIsNotNone(self._row("SELECT 1 FROM session_sync WHERE session_id='B'"))

        a2 = self._capturar("A", _user("A"))                                # el work ya es suyo
        self.assertEqual(self._punteros(), a2)
        self.assertNotEqual(a2, a)

        c = self._capturar("C", _edit(CHANGE, "C"))
        self.assertEqual(self._punteros(), c)
        self._capturar("A", _user("A"))                                     # dejó de ser suyo
        self.assertEqual(self._punteros(), c)

    def test_la_sesion_anotada_refresca_la_ruta_de_su_transcript(self):
        self._capturar("A", _edit(self.active, "A"))
        a = self._capturar("A", _user("A"), carpeta=self.home)
        self.assertEqual(self._punteros(), a)

    def test_critico_editar_un_req_no_toca_a_los_demas_del_directorio(self):
        self._memoria("active_p_otro.md", "otro")
        a = self._capturar("A", _edit(self.active, "A"))
        self.assertEqual((self._punteros(), self._punteros("otro")), (a, VACIOS))

    def test_alta_sin_toques_queda_sin_punteros_hasta_la_primera_edicion(self):
        self._capturar("B", _user("B"))
        self.assertEqual(self._punteros(), VACIOS)
        self.assertEqual(self._row("SELECT req_state, repo_path FROM work"), ("En progreso", self.repo))
        self._capturar("B", _user("B"))
        self.assertEqual(self._punteros(), VACIOS)
        a = self._capturar("A", _edit(self.active, "A", "Write"))
        self.assertEqual(self._punteros(), a)

    def test_sin_tramo_no_hay_toques(self):
        self._capturar("B", _edit(self.active, "B"))
        c = self._capturar("C", _edit(self.active, "C"))
        self._capturar("B")                                                 # nada nuevo: su toque ya se leyó
        self.assertEqual(self._punteros(), c)
        self._capturar("D")                                                 # transcript que no existe
        self.assertEqual(self._punteros(), c)

    def test_session_end_sigue_la_misma_regla(self):
        a = self._capturar("A", _edit(self.active, "A"), evento="SessionEnd")
        self.assertEqual(self._punteros(), a)
        self._capturar("B", _user("B"), evento="SessionEnd")
        self.assertEqual(self._punteros(), a)

    def test_critico_el_toque_cuenta_aunque_el_turno_termine_en_otro_cwd(self):
        """La sesión nace en self.repo (ahí están su transcript y su memoria) y cambia de cwd antes del Stop."""
        otro = os.path.join(self.base, "otro-cwd")
        carpeta = os.path.dirname(self.mem)
        a = self._capturar("A", _user("A"), _edit(self.active, "A"), cwd=otro, carpeta=carpeta)
        self.assertEqual(self._punteros(), a)
        self.assertEqual(self._row("SELECT count(*) FROM work")[0], 1, "sin work exploratorio")

    def test_los_req_de_la_memoria_del_cwd_se_siguen_atendiendo(self):
        """La sesión nació en otra carpeta, con memoria propia, y su cwd es self.repo."""
        carpeta = os.path.join(self.home, ".claude", "projects", "otra")
        os.makedirs(os.path.join(carpeta, "memory"))
        a = self._capturar("A", _edit(self.active, "A"), carpeta=carpeta)
        self.assertEqual(self._punteros(), a)

    def test_un_req_en_las_dos_memorias_queda_con_el_active_mas_reciente(self):
        carpeta = os.path.join(self.home, ".claude", "projects", "otra")
        os.makedirs(os.path.join(carpeta, "memory"))
        copia = self._memoria(os.path.join(carpeta, "memory", "active_p_con.md"), "con", estado="Viejo")
        os.utime(copia, (1, 1))
        self._capturar("A", _user("A"), carpeta=carpeta)
        self.assertEqual(self._row("SELECT req_state, count(*) FROM work"), ("En progreso", 1))
        os.utime(copia, (4e9, 4e9))
        self._capturar("A", _user("A"), carpeta=carpeta)
        self.assertEqual(self._row("SELECT req_state, count(*) FROM work"), ("Viejo", 1))
        os.remove(copia)
        legacy = self._memoria(os.path.join(carpeta, "memory", "project_p.md"), "con", estado="Legacy",
                               antes="# P\n\n## Requerimiento activo\n")
        os.utime(legacy, (4e9, 4e9))
        self._capturar("A", _user("A"), carpeta=carpeta)
        self.assertEqual(self._row("SELECT req_state, count(*) FROM work"), ("En progreso", 1))

    def test_la_memoria_sale_del_home_del_hook_y_no_de_la_ruta_del_transcript(self):
        """Con el home aislado, el transcript vive en el dir de config real: su memoria no se lee."""
        real = os.path.join(self.base, "real", ".claude", "projects", "p")
        os.makedirs(os.path.join(real, "memory"))
        with open(os.path.join(real, "memory", "active_p_ajeno.md"), "w", encoding="utf-8") as fh:
            fh.write(f"- **Nombre:** ajeno\n- **Path del proyecto:** {self.repo}\n- **Estado:** En progreso\n")
        self._capturar("A", _user("A"), carpeta=real)
        self.assertIsNone(self._punteros("ajeno"))
        self.assertEqual(self._punteros(), VACIOS)

    def test_el_nombre_tambien_sale_de_draft_changes_md(self):
        for i, draft in enumerate(("changes/2026-01-02-largo.md", "C:\\r\\changes\\2026-01-02-largo.md",
                                   "`changes/2026-01-02-largo.md` (en el repo `r`)",
                                   "(se crea al aprobar) changes/2026-01-02-largo.md")):
            with self.subTest(draft=draft):
                self._memoria("active_p_con.md", "con", draft=draft)
                de_esta = self._capturar(f"D{i}", _edit("/r/changes/2026-01-02-largo.md", f"D{i}", "MultiEdit"))
                self.assertEqual(self._punteros(), de_esta)

    def test_que_cuenta_como_toque(self):
        self._capturar("A", _edit(self.active, "A"))
        casos = {
            "copia de la app": (False, _edit(self.active, "A")),
            "copia de la CLI": (False, _edit(self.active, None, requestSessionId="A")),
            "copia de la CLI con el id propio": (False, _edit(CHANGE, "{sid}", requestSessionId="A")),
            "lectura": (False, _edit(self.active, "{sid}", "Read")),
            "NotebookEdit": (False, _edit(self.active, "{sid}", "NotebookEdit")),
            "plan aprobado": (False, _edit("/r/changes/plans/2026-12-23-con.md", "{sid}")),
            "otro Change MD": (False, _edit("/r/changes/2026-12-23-con-mas.md", "{sid}")),
            "sin sessionId": (True, _edit(self.active, None)),
            "requestSessionId propio": (True, _edit(self.active, "{sid}", requestSessionId="{sid}")),
            "active_*.md en otra carpeta": (True, _edit("/otra/memory/active_p_con.md", "{sid}")),
        }
        for i, (caso, (cuenta, linea)) in enumerate(casos.items()):
            with self.subTest(caso):
                sid = f"F{i}"
                antes = self._punteros()
                linea = {k: sid if v == "{sid}" else v for k, v in linea.items()}
                de_esta = self._capturar(sid, linea)
                self.assertEqual(self._punteros(), de_esta if cuenta else antes)

    def test_un_req_del_bloque_legacy_solo_se_toca_por_su_change_md(self):
        legacy = self._memoria("project_p.md", "viejo", antes="# P\n\n## Requerimiento activo\n")
        self._capturar("A", _edit(legacy, "A"))
        self.assertEqual(self._punteros("viejo"), VACIOS)
        b = self._capturar("B", _edit("/r/changes/2026-01-02-viejo.md", "B"))
        self.assertEqual(self._punteros("viejo"), b)

    def test_los_toques_no_dependen_de_req_link(self):
        with mock.patch.dict(sys.modules, {"req_link": None}), mock.patch.object(sys, "stderr", io.StringIO()):
            a = self._capturar("A", _edit(CHANGE, "A"))
        self.assertEqual(self._punteros(), a)

    def test_el_change_md_se_reconoce_como_en_req_link(self):
        for path in ("C:\\r\\changes\\2026-12-23-con.md", "/r/changes/2026-12-23-con.md",
                     "changes/2026-12-23-con.md", "changes\\2026-12-23-a-1.md",
                     "`changes/2026-12-23-con.md` (en `r`)", "/r/xchanges/2026-12-23-con.md",
                     "/r/changes/plans/2026-12-23-con.md", "/r/changes/2026-12-23-con.md.bak",
                     "/r/changes/2026-12-23-con.md/x", "/r/changes/2026-12-23-Con.md", "/r/Changes/2026-12-23-con.md",
                     "/r/changes/2026-12-23-con_x.md", "/r/changes/2026-12-23-.md", "/r/changes/con.md", "", None):
            with self.subTest(path=path):
                visto = req_link.name_of_path(path)
                self.assertEqual(logbook._change_name(path), visto and visto[1])

    def test_critico_no_escribe_antes_de_terminar_git(self):
        self._memoria("active_p_otro.md", "otro")
        libres = []

        def git(respuesta):
            def _git(*_args):
                con = sqlite3.connect(_db_shared.resolve_db_path(self.home), timeout=0, isolation_level=None)
                try:
                    con.execute("BEGIN IMMEDIATE")                          # falla si la captura ya tomó el candado
                    con.execute("ROLLBACK")
                    libres.append(True)
                except sqlite3.OperationalError:
                    libres.append(False)
                finally:
                    con.close()
                return respuesta
            return _git

        t = _jsonl(os.path.join(self.base, "S.jsonl"), self.repo)
        with mock.patch.object(sys, "argv", ["logbook.py", "S", self.repo, t, "Stop", NEB_ROOT, self.home]), \
                mock.patch.object(logbook, "_project_id", git("repo")), \
                mock.patch.object(logbook, "_git", git("")), \
                mock.patch.object(logbook, "_git_info", git(("main", "abc"))):
            logbook.main()
        self.assertEqual(libres, [True] * 4)                    # proyecto de los REQ, rama, raíz del cwd y su proyecto
        self.assertEqual(self._row("SELECT count(*) FROM work")[0], 2)

    def test_critico_si_el_upsert_falla_el_toque_se_relee_en_la_siguiente_captura(self):
        self._capturar("A", _user("A"))
        antes = self._row("SELECT read_byte FROM session_sync WHERE session_id='A'")
        with mock.patch.object(logbook, "_upsert_req", side_effect=sqlite3.OperationalError("database is locked")), \
                self.assertRaises(sqlite3.OperationalError):
            self._capturar("A", _edit(self.active, "A"))
        self.assertEqual(self._row("SELECT read_byte FROM session_sync WHERE session_id='A'"), antes)
        a = self._capturar("A")
        self.assertEqual(self._punteros(), a)

    def test_otra_captura_entre_la_lectura_y_la_escritura_conserva_sus_punteros(self):
        self._capturar("A", _edit(self.active, "A"))
        test = self

        class Con:
            """La conexión de A: en cuanto lee el work, C lo hace suyo."""

            def execute(self, sql, args=()):
                cur = test.con.execute(sql, args)
                if not sql.startswith("SELECT"):
                    return cur
                fila = cur.fetchone()
                otra = sqlite3.connect(_db_shared.resolve_db_path(test.home))
                otra.execute("UPDATE work SET claude_session_id='C', branch='rama-c'")
                otra.commit()
                otra.close()
                return mock.Mock(fetchone=lambda: fila)

        logbook._upsert_req(Con(), "repo", "con", "maq", "En progreso", "rama-a", "ca", self.repo, "", "{}", "A", "tA",
                            owner=False)
        self.con.commit()
        self.assertEqual(self._row("SELECT claude_session_id, branch FROM work"), ("C", "rama-c"))


class TestRamaDelRepoDelReq(_Base):
    """La rama y el commit cambian solo si el cwd de la sesión está en el repo del REQ. Con git real."""

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.base, "repó")
        self._repo(self.repo, "trabajo")
        self._repo(self.otro, "ajena")
        self.mem = os.path.join(self.home, ".claude", "projects", "p", "memory")
        os.makedirs(self.mem)
        self.active = os.path.join(self.mem, "active_p_con.md")
        self._activo(self.repo)

    def _activo(self, ruta, nombre="con"):
        with open(self.active, "w", encoding="utf-8") as fh:
            fh.write(f"- **Nombre:** {nombre}\n- **Path del proyecto:** {ruta}\n- **Estado:** En progreso\n")

    def _repo(self, path, rama):
        os.makedirs(path, exist_ok=True)
        self._git(path, "init", "-q")
        self._git(path, "checkout", "-q", "-b", rama)
        self._commit(path)

    def _git(self, path, *args):
        return subprocess.run(["git", "-C", path, *args], capture_output=True, check=True).stdout.decode().strip()

    def _commit(self, path):
        self._git(path, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "--allow-empty",
                  "-m", "c")

    def _capturar(self, sid, cwd, *lineas):
        t = os.path.join(os.path.dirname(self.mem), sid + ".jsonl")
        with open(t, "a", encoding="utf-8") as fh:
            fh.writelines(json.dumps(linea) + "\n" for linea in lineas)
        with mock.patch.object(sys, "argv", ["logbook.py", sid, cwd, t, "Stop", NEB_ROOT, self.home]):
            logbook.main()
        return self._row("SELECT claude_session_id, branch, head_commit FROM work WHERE mode='req' ORDER BY id DESC")

    def _head(self, path):
        return self._git(path, "rev-parse", "--short", "HEAD")

    def test_critico_otro_repo_o_ninguno_conservan_la_rama_y_el_commit(self):
        sub = os.path.join(self.repo, "sub")
        os.makedirs(sub)
        de_a = ("A", "trabajo", self._head(self.repo))
        self.assertEqual(self._capturar("A", sub, _edit(self.active, "A")), de_a, "una subcarpeta es el mismo repo")
        self.assertEqual(self._capturar("A", self.otro, _user("A")), de_a)
        self.assertEqual(self._capturar("A", self.base, _user("A")), de_a)
        self.assertEqual(self._capturar("C", self.otro, _edit(self.active, "C")), ("C", *de_a[1:]))
        self._commit(self.repo)
        self.assertEqual(self._capturar("C", self.repo, _user("C")), ("C", "trabajo", self._head(self.repo)))

    def test_alta_desde_otro_repo_queda_con_sesion_y_sin_rama(self):
        self.assertEqual(self._capturar("A", self.otro, _edit(self.active, "A")), ("A", None, None))

    def test_un_worktree_del_mismo_remoto_es_el_repo_del_req(self):
        self._git(self.repo, "remote", "add", "origin", "https://example.com/o/r.git")
        wt = os.path.join(self.base, "wt")
        self._git(self.repo, "worktree", "add", "-q", "-b", "paralela", wt)
        self.assertEqual(self._capturar("A", wt, _edit(self.active, "A")), ("A", "paralela", self._head(wt)))

    def test_la_ruta_del_req_puede_llevar_acentos_graves_o_una_nota(self):
        con_parentesis = os.path.join(self.base, "repo (2)")
        self._repo(con_parentesis, "trabajo")
        for i, (ruta, repo) in enumerate((
                (f"`{self.repo}`", self.repo),
                (f"`{self.repo}` (rama `x`, un commit)", self.repo),
                (f"{self.repo} (registro; worktree `{self.otro}`)", self.repo),
                (f"{self.repo} (uno) y {self.otro} (dos)", self.repo),
                (con_parentesis, con_parentesis))):
            with self.subTest(ruta=ruta):
                self._activo(ruta, f"con-{i}")
                self.assertEqual(self._capturar(f"A{i}", self.otro, _edit(self.active, f"A{i}")), (f"A{i}", None, None))
                self.assertEqual(self._capturar(f"A{i}", repo, _user(f"A{i}")), (f"A{i}", "trabajo", self._head(repo)))

    def test_la_ruta_del_req_puede_empezar_en_el_home_o_tener_la_forma_de_git_bash(self):
        repo = os.path.join(self.home, "repo-h")
        self._repo(repo, "trabajo")
        # Sin remoto, el nombre de la carpeta coincide aunque la ruta no se resuelva.
        self._git(repo, "remote", "add", "origin", "https://example.com/o/h.git")
        rutas = ["~/repo-h", "`~/repo-h` (una nota)"]
        if sys.platform == "win32":
            unidad, resto = os.path.splitdrive(repo)
            rutas.append("/" + unidad[0].lower() + resto.replace("\\", "/"))
        for i, ruta in enumerate(rutas):
            with self.subTest(ruta=ruta):
                self._activo(ruta, f"home-{i}")
                self.assertEqual(self._capturar(f"H{i}", self.otro, _edit(self.active, f"H{i}")), (f"H{i}", None, None))
                self.assertEqual(self._capturar(f"H{i}", repo, _user(f"H{i}")), (f"H{i}", "trabajo", self._head(repo)))

    def test_si_git_falla_se_conservan_la_rama_y_el_commit(self):
        de_a = self._capturar("A", self.repo, _edit(self.active, "A"))
        for info in ((None, None), ("trabajo", None), (None, "abc1234")):
            with self.subTest(info=info), mock.patch.object(logbook, "_git_info", return_value=info):
                self.assertEqual(self._capturar("A", self.repo, _user("A")), de_a)
        self.assertEqual(de_a, ("A", "trabajo", self._head(self.repo)))


if __name__ == "__main__":
    unittest.main()
