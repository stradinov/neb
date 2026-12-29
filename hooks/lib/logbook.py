#!/usr/bin/env python3
"""
logbook.py — bitácora de relevo de neb: base local de trabajos a medias (<datos>/neb.db: la carpeta de datos de
neb_paths, ~/.neb o NEB_DATA), para retomarlos.

Dos modos (dispatch en __main__):
  • captura — lo dispara el hook `logbook-sync` en Stop/SessionEnd/PreCompact: registra estado +
      transcript_path del work activo en la base local. De la conversación solo se guarda el resumen del
      exploratorio: el primer mensaje del dev recortado a 120 caracteres (_first_user_prompt). Fuera de eso
      la captura solo lee el tramo nuevo del .jsonl (ver _read_chunk), sin guardarlo: para saber qué REQ editó
      la sesión (_read_touches) y para el REQ vinculado. Entra SOLO con exactamente 6 posicionales, un primer
      argumento que no es verbo y un cuarto argumento que es uno de CAPTURE_EVENTS.
  • CLI (list/show/rename/archive/link/trace/unlink) — lo invoca el comando/skill `/logbook`. `link`,
      `trace` y `unlink` (REQ vinculado, E2) viven en req_link.py. Cualquier otro primer argumento,
      «subcomando desconocido».

Si la base sigue en ~/.claude (donde vivía hasta 7.x) y la carpeta de datos no tiene una usable, la captura no
crea nada y el CLI responde {ok: false, motivo: "base-sin-mudar", ...} con la migración guiada que la muda
(8.0.0:mover-base; ver _db_shared.prepare_default_db).
Filosofía: defensivo — exit 0 siempre; errores a stderr, nunca bloquean al dev.

Args posicionales del modo captura (los arma el wrapper desde el stdin JSON del hook):
  1 session_id  2 cwd  3 transcript_path  4 event_name  5 guide_dir (NEB_HOME)  6 home_dir
"""

import json
import os
import re
import sqlite3
import sys

from _db_shared import (
    _connect, INITIAL_SCHEMA_PATH, DbUnavailable, prepare_default_db,
    with_write_tx, _safe_rollback,
    now_iso, posix_to_win, encode_cwd, find_active_reqs, resolve_memory_dir,
    _basename, _hostname, _git, _git_info, _project_id, _expand_user,
)


# =========================================================================== captura

def main():
    if len(sys.argv) < 7:
        return

    session_id     = sys.argv[1]
    cwd            = posix_to_win(sys.argv[2])
    transcript_arg = posix_to_win(sys.argv[3])
    event_name     = sys.argv[4]
    guide_dir      = posix_to_win(sys.argv[5])        # lo siguen enviando los wrappers; ya no decide el esquema
    home_dir       = posix_to_win(sys.argv[6]) or os.path.expanduser("~")

    if not session_id or not cwd or not transcript_arg:
        return

    jsonl_path   = transcript_arg

    machine = _hostname()
    # Si el mismo REQ está en dos memorias queda el último: el de un active_*.md y, entre iguales, el más reciente.
    active_reqs = sorted((a for d in _memory_dirs(home_dir, cwd, jsonl_path) for a in find_active_reqs(d)),
                         key=lambda a: (_basename(a["file"]).startswith("active_"), a["mtime"]))

    try:
        con = _open_db(home_dir)                       # esquema del árbol de este módulo, nunca el de NEB_HOME
    except DbUnavailable as e:
        # El stderr del hook se descarta: lo hacen visible el aviso de migración del inicio de sesión (al-iniciar) y `neb-migrate.py status`.
        print(f"[logbook] captura omitida ({e.motivo}): {e.detalle}", file=sys.stderr)
        return
    if con is None:
        return
    try:
        # Lo que no escribe (tramo y git) va antes de la primera escritura: el candado no se retiene durante git.
        chunk, end = _read_chunk(con, session_id, jsonl_path)
        touches = _read_touches(chunk, session_id)
        paths = [a.get("project_path") or cwd for a in active_reqs]
        ids = {p: _project_id(p) for p in dict.fromkeys(paths)}
        branch, head = _git_info(cwd)
        # Proyecto del cwd, None fuera de un repo o si git falló. La raíz sale de la ruta relativa, no de
        # --show-toplevel, que _git decodifica mal si la ruta lleva acentos.
        up = _git(cwd, "rev-parse", "--show-cdup") if active_reqs and branch and head else None
        here = None if up is None else _project_id(os.path.normpath(os.path.join(cwd, up)))
        # El work conserva el project del texto crudo, que es su llave; solo la comparación usa la ruta sin nota.
        plain = {p: _plain_path(p, home_dir) for p in ids}
        mine = {p for p, i in ids.items() if here == (i if plain[p] == p else _project_id(plain[p]))}
        # Los upserts van primero: son los que lanzan con la base bloqueada, y el cursor no debe avanzar sin ellos.
        if active_reqs:
            # N REQ activos (incluye varios del mismo proyecto)
            for active, path in zip(active_reqs, paths):
                req_slug = active.get("name") or "sin-nombre"
                payload  = json.dumps({
                    "plan": active.get("plan", ""),
                    "next_steps": active.get("next_steps", ""),
                    "files": active.get("files", ""),
                    "pending_delivery": active.get("pending_delivery", ""),
                }, ensure_ascii=False)
                _upsert_req(con, ids[path], req_slug, machine, active.get("state", ""),
                            branch, head, active.get("project_path", ""), active.get("draft", ""),
                            payload, session_id, jsonl_path, owner=_is_touched(active, touches),
                            in_repo=path in mine)
        else:
            summary = _first_user_prompt(jsonl_path)
            _upsert_exploratory(con, session_id, machine, summary, branch, head, cwd, jsonl_path)
        _register_session(con, session_id, jsonl_path)
        if not _advance_cursor(con, session_id, jsonl_path, end):
            chunk = None                              # el tramo se relee en la siguiente captura
        con.commit()
        _after_capture(con, session_id, chunk, event_name)      # E2: nunca afecta lo ya confirmado
    finally:
        con.close()


def _after_capture(con, session_id, chunk, event_name):
    """E2 (REQ vinculado). Corre DESPUÉS del commit de la captura; cualquier error se avisa y se descarta.
    En SessionEnd sale antes de tocar la base. Si req_link falta (o vale None en sys.modules), el import
    falla dentro del try y la captura no se entera."""
    if not chunk or event_name == "SessionEnd":
        return
    try:
        import req_link
        req_link.after_capture(con, session_id, chunk)
    except Exception as e:
        _safe_rollback(con)
        print(f"[logbook] aviso: vínculo de REQ omitido: {e}", file=sys.stderr)


# --------------------------------------------------------------------------- memoria de la sesión

def _memory_dirs(home_dir, cwd, jsonl_path):
    """Directorios de memoria cuyos REQ activos atiende la captura: el del cwd del evento y el de la carpeta de
    proyecto del transcript. Difieren cuando la sesión cambió de cwd: su memoria sigue en la carpeta donde nació, y
    un toque leído sin ver ese REQ se perdería, porque el cursor avanza. De la ruta del transcript solo se toma el
    nombre de la carpeta: el home es siempre el que recibe el hook. No cubre la sesión que nace en un worktree, cuya
    memoria es la de la carpeta del repo principal, ni el autoMemoryDirectory del proyecto donde nació la sesión:
    resolve_memory_dir solo lee el settings de proyecto del cwd."""
    folders = (encode_cwd(cwd), _basename(os.path.dirname(jsonl_path)))
    dirs = dict.fromkeys(resolve_memory_dir(home_dir, cwd, f) for f in folders if f)
    return [d for d in dirs if os.path.isdir(d)]


def _plain_path(text, home_dir):
    """Ruta con la que empieza un «Path del proyecto», para git: sin acentos graves ni la nota entre paréntesis que
    la sigue, y con `~/` y la forma `/c/…` de Git Bash resueltas. El texto tal cual si no tiene ninguna de esas
    formas o ya es un directorio."""
    if os.path.isdir(text):
        return text
    m = re.match(r"\s*(?:`([^`]+)`|(.+?)\s+\()", text)
    return posix_to_win(_expand_user((m.group(1) or m.group(2)) if m else text, home_dir))


# --------------------------------------------------------------------------- toques
# Qué REQ editó la sesión: solo ella escribe la sesión, el transcript, la rama y el commit de su work.

# Misma forma que req_link.CHANGE_RE, que no se importa: ese módulo es opcional para la captura.
_CHANGE_FORM = r"changes[\\/]\d{4}-\d{2}-\d{2}-([a-z0-9-]+)\.md(?![\w.\\/-])"
_CHANGE_RE = re.compile(r"(?:^|[\\/])" + _CHANGE_FORM)
# `Draft changes MD` es texto, no una ruta: puede llevarla entre acentos graves o después de una nota.
_DRAFT_RE = re.compile(r"(?<![\w-])" + _CHANGE_FORM)
_WRITE_TOOLS = {"Write", "Edit", "MultiEdit"}


def _change_name(text, form=_CHANGE_RE):
    """<nombre> de `changes/AAAA-MM-DD-<nombre>.md`, o None si el texto no tiene esa forma."""
    m = form.search(text or "")
    return m.group(1) if m else None


def _read_touches(chunk, session_id):
    """(nombres de Change MD, nombres de archivo active_*.md) que la sesión escribió en el tramo con Write, Edit o
    MultiEdit. Cuenta la llamada, aunque la edición haya fallado, igual que en usage-tracker.py. Una copia de la
    conversación (fork) trae las líneas de la sesión de origen con el `sessionId` o el `requestSessionId` de esta: no
    cuentan."""
    changes, actives = set(), set()
    for line in (chunk or "").split("\n"):
        if '"tool_use"' not in line or not ("changes" in line or "active_" in line):
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if not isinstance(obj, dict) or any(obj.get(k) not in (None, session_id)
                                            for k in ("sessionId", "requestSessionId")):
            continue
        msg = obj.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        for block in content if isinstance(content, list) else ():
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            if block.get("name") not in _WRITE_TOOLS:
                continue
            inp = block.get("input")
            path = inp.get("file_path") if isinstance(inp, dict) else None
            if not isinstance(path, str):
                continue
            changes.add(_change_name(path))
            if _basename(path).startswith("active_"):
                actives.add(_basename(path))
    changes.discard(None)
    return changes, actives


def _is_touched(active, touches):
    """True si los toques incluyen el Change MD del REQ (por su `Nombre` o por el de `Draft changes MD`) o su
    active_*.md. Un REQ del bloque legacy de un project_*.md solo se toca por su Change MD: ese archivo de
    memoria no es solo del REQ."""
    changes, actives = touches
    return (active.get("name") in changes or _change_name(active.get("draft"), _DRAFT_RE) in changes
            or _basename(active.get("file")) in actives)


# --------------------------------------------------------------------------- DB
# _connect / _migrate viven en _db_shared.py; aquí solo viven los upserts específicos del logbook.

def _upsert_req(con, project, req_slug, machine, state, branch, head,
                repo_path, change_md, payload, session_id, transcript_path, owner=True, in_repo=True):
    """Upsert del work del REQ. Devuelve su id local. repo_path se refresca con el «Path del proyecto»
    vigente (un REQ que pasa a otro checkout lo sigue); vacío conserva el anterior. La sesión, el transcript, la
    rama y el commit solo se escriben con `owner` (la sesión editó el REQ) o si el work ya es de esta sesión; en un
    alta sin `owner` quedan en NULL. La rama y el commit, además, solo con `in_repo` (el cwd está en el repo del
    REQ): sin él conservan los anteriores, o quedan en NULL en un alta."""
    ts = now_iso()
    row = con.execute(
        "SELECT id FROM work WHERE mode='req' AND project=? AND req_slug=?",
        (project, req_slug)).fetchone()
    if row:
        con.execute(
            "UPDATE work SET req_state=?, change_md=?, payload_json=?, "
            "repo_path=COALESCE(NULLIF(?, ''), repo_path), updated_at=? WHERE id=?",
            (state, change_md, payload, repo_path, ts, row[0]))
        # La condición va en el WHERE, ya con el candado del UPDATE anterior: leída en el SELECT de arriba, otra
        # captura podría cambiar la sesión del work antes de este UPDATE.
        con.execute(
            "UPDATE work SET claude_session_id=?, transcript_path=? WHERE id=? AND (? OR claude_session_id=?)",
            (session_id, transcript_path, row[0], owner, session_id))
        if in_repo:
            con.execute("UPDATE work SET branch=?, head_commit=? WHERE id=? AND claude_session_id=?",
                        (branch, head, row[0], session_id))
        return row[0]
    if not owner:
        session_id = transcript_path = None
    if not (owner and in_repo):
        branch = head = None
    cur = con.execute(
        "INSERT INTO work (mode, project, req_slug, req_state, branch, "
        "head_commit, repo_path, change_md, payload_json, origin_machine, "
        "claude_session_id, transcript_path, created_at, updated_at) "
        "VALUES ('req',?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (project, req_slug, state, branch, head, repo_path, change_md, payload,
         machine, session_id, transcript_path, ts, ts))
    return cur.lastrowid


def _upsert_exploratory(con, session_id, machine, summary, branch, head, cwd, transcript_path):
    """Upsert del work exploratorio de la sesión. Devuelve su id local."""
    ts = now_iso()
    payload = json.dumps({"summary": summary}, ensure_ascii=False)
    row = con.execute(
        "SELECT id FROM work WHERE mode='exploratory' AND claude_session_id=?",
        (session_id,)).fetchone()
    if row:
        con.execute(
            "UPDATE work SET payload_json=?, branch=?, head_commit=?, transcript_path=?, "
            "updated_at=? WHERE id=?",
            (payload, branch, head, transcript_path, ts, row[0]))
        return row[0]
    cur = con.execute(
        "INSERT INTO work (mode, branch, head_commit, repo_path, "
        "payload_json, origin_machine, claude_session_id, transcript_path, "
        "created_at, updated_at) VALUES ('exploratory',?,?,?,?,?,?,?,?,?)",
        (branch, head, cwd, payload, machine, session_id, transcript_path, ts, ts))
    return cur.lastrowid


# --------------------------------------------------------------------------- registro de sesión
# Una fila por sesión en session_sync: ruta del .jsonl y cursor de lectura del .jsonl (read_byte, ver
# _read_chunk y _advance_cursor). No guarda texto de la conversación.

def _register_session(con, session_id, transcript_path):
    """Alta o actualización de la fila de la sesión, en la misma transacción de la captura. Refresca la ruta
    del .jsonl. Best-effort."""
    try:
        ts = now_iso()
        cur = con.execute("UPDATE session_sync SET transcript_path=?, updated_at=? WHERE session_id=?",
                          (transcript_path, ts, session_id))
        if cur.rowcount == 0:
            con.execute("INSERT OR IGNORE INTO session_sync (session_id, transcript_path, updated_at) "
                        "VALUES (?,?,?)", (session_id, transcript_path, ts))
    except sqlite3.Error as e:
        print(f"[logbook] aviso: no se pudo registrar la sesión {session_id}: {e}", file=sys.stderr)


def _read_new_chunk(con, session_id, jsonl_path):
    """Lee el tramo nuevo y avanza el cursor en un paso. La captura usa las dos mitades por separado
    (_read_chunk y _advance_cursor), con sus escrituras en medio."""
    chunk, end = _read_chunk(con, session_id, jsonl_path)
    return chunk if _advance_cursor(con, session_id, jsonl_path, end) else None


def _read_chunk(con, session_id, jsonl_path):
    """Lee el tramo NUEVO del .jsonl desde el cursor de la sesión (session_sync.read_byte), sin escribir, y
    devuelve (texto decodificado, byte final): insumo de los toques y de E2 (req_link.after_capture).
    (None, None) en las salidas tempranas (sin .jsonl, nada nuevo) y ante error. Best-effort: nunca rompe la
    captura. Si transcript_local sigue en la base (la limpieza de la migración falló en esta conexión), el cursor
    es el mayor entre read_byte y su MAX(byte_to): la sesión no se relee desde el byte 0."""
    try:
        if not jsonl_path or not os.path.isfile(jsonl_path):
            return None, None
        row = con.execute("SELECT read_byte FROM session_sync WHERE session_id=?", (session_id,)).fetchone()
        start = (row[0] or 0) if row else 0
        try:    # la limpieza de la migración no terminó en esta conexión: vale el cursor heredado
            legacy = con.execute("SELECT MAX(byte_to) FROM transcript_local WHERE session_id=?",
                                 (session_id,)).fetchone()
            if legacy and legacy[0] and legacy[0] > start:
                start = legacy[0]
        except sqlite3.OperationalError:
            pass                                      # sin transcript_local: el caso normal tras migrar
        size = os.path.getsize(jsonl_path)
        if size <= start:
            return None, None
        with open(jsonl_path, "rb") as f:
            f.seek(start)
            chunk = f.read(size - start)              # exactamente el tramo medido
        if not chunk:
            return None, None
        return chunk.decode("utf-8", errors="replace"), start + len(chunk)
    except (OSError, sqlite3.Error):
        return None, None                             # best-effort: la captura nunca falla por la lectura


def _advance_cursor(con, session_id, jsonl_path, end):
    """Avanza el cursor de la sesión a `end`, sin bajarlo. La fila la crea _register_session antes; si faltara, se
    crea aquí. False si no hay tramo (`end` None) o si falla la escritura: el tramo se relee en la siguiente
    captura."""
    if end is None:
        return False
    try:
        cur = con.execute("UPDATE session_sync SET read_byte=MAX(read_byte, ?) WHERE session_id=?", (end, session_id))
        if cur.rowcount == 0:
            con.execute("INSERT OR IGNORE INTO session_sync (session_id, transcript_path, read_byte, updated_at) "
                        "VALUES (?,?,?,?)", (session_id, jsonl_path, end, now_iso()))
        return True
    except sqlite3.Error:
        return False                                  # best-effort, como la lectura


# ----------------------------------------------------------------------- memoria
# find_active_reqs (plural, soporta N REQ activos) y el parser _field viven ahora en
# _db_shared.py — fuente única (antes había 2 copias); usage-tracker.py ya no la usa desde 6.29.0.


def _first_user_prompt(jsonl_path, limit=120):
    """Primer turno de usuario con texto (resumen del tema en modo exploratorio)."""
    if not os.path.isfile(jsonl_path):
        return ""
    try:
        with open(jsonl_path, encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if entry.get("type") != "user":
                    continue
                msg = entry.get("message") or {}
                content = msg.get("content")
                text = ""
                if isinstance(content, str):
                    text = content
                elif isinstance(content, list):
                    text = " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
                text = text.strip()
                if text and not text.startswith("<"):
                    return text[:limit]
    except OSError:
        pass
    return ""


# =========================================================================== CLI (/logbook)
# Siempre contra la base local (<datos>/neb.db). Salida por stdout: el wrapper del skill descarta stderr.

CLI_CMDS = {"list", "show", "rename", "archive", "link", "trace", "unlink"}

# Eventos en que hooks/hooks.json registra el hook logbook-sync: solo con uno de ellos se entra a captura.
CAPTURE_EVENTS = {"Stop", "SessionEnd", "PreCompact"}

def _open_db(home_dir):
    """Base por omisión (<datos>/neb.db) con el esquema inicial del árbol de este módulo, con o sin NEB_HOME
    (6.48.0). Pasa por el `_connect` de este módulo para que las pruebas que lo parchean sigan vigilando la
    captura. Lanza UnmovedDb, antes de crear nada, si la base sigue en ~/.claude sin mudar; puede lanzar
    DbUnavailable (también si la carpeta de datos es un enlace)."""
    return _connect(prepare_default_db(home_dir), INITIAL_SCHEMA_PATH)


def _db_for_cli():
    # Puede lanzar DbUnavailable: lo atrapa cli_main una sola vez.
    return _open_db(os.path.expanduser("~"))


def cli_list(_args):
    con = _db_for_cli()
    if con is None:
        print("[]"); return
    rows = con.execute(
        "SELECT id, mode, COALESCE(project,''), COALESCE(req_slug,''), COALESCE(req_state,''), updated_at "
        "FROM work WHERE archived_at IS NULL ORDER BY updated_at DESC").fetchall()
    con.close()
    print(json.dumps([
        {"id": r[0], "mode": r[1], "project": r[2], "req_slug": r[3], "req_state": r[4], "updated_at": r[5]}
        for r in rows
    ], ensure_ascii=False, indent=2))


# Columnas que muestra `show`, en lista explícita: en una base donde el borrado del esquema retirado no
# corrió, SELECT * mostraría columnas que ya no significan nada.
_SHOW_COLS = ("id", "mode", "project", "req_slug", "req_state", "branch", "head_commit", "repo_path",
              "change_md", "payload_json", "origin_machine", "claude_session_id", "claude_session_name",
              "transcript_path", "created_at", "updated_at", "archived_at")


def cli_show(args):
    if not args:
        print("uso: show <id>"); return
    con = _db_for_cli()
    if con is None:
        return
    r = con.execute(f"SELECT {', '.join(_SHOW_COLS)} FROM work WHERE id=?", (args[0],)).fetchone()
    con.close()
    if not r:
        print(f"work {args[0]} no encontrado"); return
    print(json.dumps(dict(zip(_SHOW_COLS, r)), ensure_ascii=False, indent=2, default=str))


def cli_rename(args):
    if len(args) < 2:
        print("uso: rename <id> <new_req_slug>"); return
    con = _db_for_cli()
    if con is None:
        return

    # Simetría transaccional con pendings: BEGIN IMMEDIATE + COMMIT/ROLLBACK con retry ante BUSY.
    def _do(c):
        c.execute("UPDATE work SET req_slug=?, updated_at=? WHERE id=? AND mode='req'",
                  (args[1], now_iso(), args[0]))

    with_write_tx(con, _do); con.close()
    print(f"rename OK (work {args[0]} → {args[1]}).")


def cli_archive(args):
    """Archiva el work (cierre del REQ) y cierra los pendientes abiertos ligados a él."""
    if not args:
        print("uso: archivar <id>"); return
    wid = args[0]
    con = _db_for_cli()
    if con is None:
        return

    # BEGIN IMMEDIATE antes del primer write (y del SAVEPOINT del gancho): on_work_archived usa un
    # SAVEPOINT que EXIGE estar dentro de una transacción.
    def _do(c):
        c.execute("UPDATE work SET archived_at=? WHERE id=? AND archived_at IS NULL", (now_iso(), wid))
        # Gancho best-effort: si pendings no importa o falla, el archive del work NO se rompe.
        # on_work_archived hace ROLLBACK TO SAVEPOINT propio ante error y re-lanza; se traga aquí
        # para que el COMMIT del work siga su curso.
        try:
            import pendings
            pendings.on_work_archived(c, wid)
        except Exception as e:
            print(f"[logbook] aviso: on_work_archived omitido: {e}", file=sys.stderr)

    with_write_tx(con, _do); con.close()
    print(f"archive OK (work {wid}).")


def cli_main(argv):
    # Windows: con stdout entubado en cp1252, un carácter fuera de la página (→, ↔) lanza
    # UnicodeEncodeError, el except del __main__ lo absorbe y la salida queda vacía con exit 0.
    # Mismo bloque que pendings.cli_main.
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    cmd, rest = argv[0], argv[1:]
    try:
        if cmd == "list":
            cli_list(rest)
        elif cmd == "show":
            cli_show(rest)
        elif cmd == "rename":
            cli_rename(rest)
        elif cmd == "archive":
            cli_archive(rest)
        elif cmd in ("link", "trace", "unlink"):
            # REQ vinculado (E2). Import perezoso.
            # JSON en stdout siempre: una excepción (base bloqueada, error de sqlite, import fallido) sale
            # como {ok: false}; una salida vacía se leería como «árbol anterior a estos verbos».
            try:
                import req_link
                getattr(req_link, "cli_" + cmd)(rest, _db_for_cli)
            except DbUnavailable as e:
                print(json.dumps(e.to_dict(), ensure_ascii=False))
            except Exception as e:
                print(json.dumps({"ok": False, "motivo": f"error: {e}"}, ensure_ascii=False))
        else:
            print(f"subcomando desconocido: {cmd}")
    except DbUnavailable as e:
        print(json.dumps(e.to_dict(), ensure_ascii=False))


if __name__ == "__main__":
    try:
        args = sys.argv[1:]
        if args and args[0] in CLI_CMDS:
            cli_main(args)
        elif len(args) == 6 and args[3] in CAPTURE_EVENTS:
            main()
        elif args:
            cli_main(args)
    except Exception as e:
        print(f"[logbook] ERROR inesperado: {e}", file=sys.stderr)
    sys.exit(0)
