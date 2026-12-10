"""
workspace_sync — mantiene al día el clon del espacio de trabajo (`NEB_WORKSPACE`) al iniciar sesión (Neb, desde 8.18.0).

Dos piezas (documento: tooling/workspace-sync.md):

  al_iniciar   la entrada de SessionStart (hooks/hooks.json, matchers startup y clear). No toca la red: emite la
               presentación y los avisos pendientes, y lanza el worker desacoplado. La sesión no lo espera.
  run_worker   el proceso desacoplado: espera, toma el candado, clasifica el clon y, si procede, hace `git fetch`
               de la rama actual y `git merge --ff-only` del commit que llegó. Deja en el estado lo que la
               siguiente sesión debe saber.

Estado: <datos>/state/workspace-sync/state.json. Guarda constancias de un momento (qué se presentó, qué avance
hizo el worker, qué bloqueo ya se avisó), no el estado del clon: ese se recalcula del repo en cada corrida.

    presentado          {"ruta", "fecha"}: a qué ruta se le emitió la presentación
    pendiente           {"de", "a", "huella_de", "huella_a", "fecha"}: avance hecho y sin avisar
    bloqueo             {"estado", "clave"}: por qué el clon no avanza (lo escribe el worker)
    avisado             {"estado", "clave"}: el bloqueo que ya se avisó
    fetch_falla_desde   fecha y hora del primer `fetch` fallido de la racha vigente

Al leerlo se descarta lo que no tenga la forma esperada (`_clean`): el archivo es local, pero su texto llega al
aviso y un valor torcido no debe apagar la entrada.

El aviso lleva conteos, hashes y banderas; nunca nombres de archivo, de rama ni mensajes de commit: los controla
quien escribe en el remoto y el aviso entra al contexto de Claude.
"""

import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time

import _guided
import neb_paths

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STATE_NAME = "workspace-sync"
GRACE = 5.0              # s que espera el worker antes de tocar el árbol: las partes del arranque ya se ensamblaron
LOCAL_TIMEOUT = 15       # s por comando local de git del worker
ENTRY_TIMEOUT = 4        # s por comando local de git de la entrada (el timeout de la entrada es 15)
KILL_TIMEOUT = 3         # s que se espera a `taskkill`, y luego 2 más al proceso: la entrada no pasa de ~9 s
FETCH_TIMEOUT = 30       # s del fetch; al pasarlo se mata su árbol de procesos
MERGE_TIMEOUT = 300      # s de espera al merge (los hooks de git del clon corren dentro); no se mata
STALE_DAYS = 7           # días de `fetch` fallido seguidos antes de avisar
SAVE_TRIES = 5           # intentos de guardar el estado tras mover el clon
SAVE_PAUSE = 0.2         # s entre esos intentos
HEX_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
STAMP_FMT = "%Y-%m-%dT%H:%M:%S"
OP_MARKERS = ("MERGE_HEAD", "rebase-merge", "rebase-apply", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_LOG",
              "index.lock")
INSTRUCTION_DIRS = ("skills", "agents", "commands", ".claude")
INSTRUCTION_FILES = ("claude.md", "claude.local.md")
LINK_MODES = ("120000", "160000")     # enlace simbólico y submódulo: no son un `.md` aunque se llamen así
# Las variables que desvían un comando a otro repo: la lista de `git rev-parse --local-env-vars` (git 2.56).
LOCAL_ENV_VARS = ("GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG", "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT",
                  "GIT_OBJECT_DIRECTORY", "GIT_DIR", "GIT_WORK_TREE", "GIT_IMPLICIT_WORK_TREE", "GIT_GRAFT_FILE",
                  "GIT_INDEX_FILE", "GIT_NO_REPLACE_OBJECTS", "GIT_REPLACE_REF_BASE", "GIT_PREFIX",
                  "GIT_SHALLOW_FILE", "GIT_COMMON_DIR")

# Estados del clon (tooling/workspace-sync.md § "Estados").
SIN_REPO, NO_RAIZ, SIN_UPSTREAM, EN_CURSO = "sin-repo", "no-raiz", "sin-upstream", "operacion-en-curso"
FETCH_FALLO, AL_DIA, AVANZO, CHOCA, DIVERGIDO = "fetch-fallo", "al-dia", "avanzo", "choca", "divergido"

HEADER = "\n> **Aviso del espacio de trabajo de Neb (no es una parte del arranque):** "
TELL = "Díselo al dev en una línea al cierre de tu primera respuesta, una sola vez por conversación. "
OFF = "Se apaga con `neb_paths.py set workspace.sync.enabled false` (`tooling/workspace-sync.md` en el repo de Neb)."


# --------------------------------------------------------------------------- estado en disco

def state_folder(home=None, env=None):
    return neb_paths.state_dir(STATE_NAME, home, env)


def state_path(home=None, env=None):
    return os.path.join(state_folder(home, env), "state.json")


def lock_path(home=None, env=None):
    return os.path.join(state_folder(home, env), "lock")


def load_state(home=None, env=None):
    """El estado, o {} si falta o no es un objeto JSON legible. Nunca levanta."""
    try:
        with open(state_path(home, env), encoding="utf-8") as f:
            value = json.load(f)
    except (OSError, ValueError):
        return {}
    return _clean(value)


def _clean(value):
    """Solo los campos con la forma esperada; lo demás se descarta."""
    if not isinstance(value, dict):
        return {}
    state = {}

    def date(v):
        return v if isinstance(v, str) and DATE_RE.match(v) else None

    pres = value.get("presentado")
    if isinstance(pres, dict) and isinstance(pres.get("ruta"), str):
        state["presentado"] = {"ruta": pres["ruta"], "fecha": date(pres.get("fecha"))}
    pend = value.get("pendiente")
    if isinstance(pend, dict) and all(isinstance(pend.get(k), str) and HEX_RE.match(pend[k]) for k in ("de", "a")):
        state["pendiente"] = {"de": pend["de"], "a": pend["a"], "fecha": date(pend.get("fecha"))}
        for k in ("huella_de", "huella_a"):
            state["pendiente"][k] = pend.get(k) if isinstance(pend.get(k), str) else None
    for name in ("bloqueo", "avisado"):
        b = value.get(name)
        if (isinstance(b, dict) and isinstance(b.get("estado"), str) and b["estado"] in BLOCK_TEXT
                and isinstance(b.get("clave"), str)):
            state[name] = {"estado": b["estado"], "clave": b["clave"]}
    since = value.get("fetch_falla_desde")
    if isinstance(since, str):
        try:
            time.strptime(since, STAMP_FMT)
            state["fetch_falla_desde"] = since
        except ValueError:
            pass
    return state


def save_state(state, home=None, env=None):
    """Escritura atómica. ValueError si la carpeta o el archivo es un enlace (Neb no escribe a través de
    enlaces: hooks/README.md § "Rutas del dev: identidad y escritura"); OSError si no se puede escribir."""
    folder = neb_paths.ensure_dir(state_folder(home, env), root=neb_paths.data_dir(home, env))
    path = state_path(home, env)
    if neb_paths.is_link(path):
        raise ValueError(f"{path} es un enlace: Neb no escribe a través de enlaces")
    fd, tmp = tempfile.mkstemp(prefix="state.json.", suffix=".tmp", dir=folder)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def take_lock(home=None, env=None):
    """El candado entre corridas (entrada y worker). Devuelve el descriptor; None si otra corrida lo tiene.
    OSError o ValueError si la carpeta de estado no se puede usar (enlace, sin permiso): entonces no corre nada."""
    folder = neb_paths.ensure_dir(state_folder(home, env), root=neb_paths.data_dir(home, env))
    return _guided.try_lock(os.path.join(folder, "lock"))


def enabled(home=None, env=None):
    try:
        return neb_paths.section("workspace.sync", home, env).get("enabled", True) is not False
    except Exception:  # noqa: BLE001 — leer la config nunca impide el arranque
        return True


def _today(now):
    return time.strftime("%Y-%m-%d", time.localtime(now))


# --------------------------------------------------------------------------- git

def _kill_tree(proc):
    """Mata el proceso y sus hijos (el `ssh` o el ayudante de credenciales que `git fetch` lanzó)."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=KILL_TIMEOUT,
                           creationflags=0x08000000)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except Exception:  # noqa: BLE001
        try:
            proc.kill()
        except Exception:  # noqa: BLE001
            pass


def find_git(env):
    """La ruta absoluta de git, buscada solo en las carpetas absolutas de PATH. Lanzar `git` por nombre haría que
    Windows mirara antes la carpeta actual, que en la entrada es el proyecto que el dev abrió: un `git.exe`
    plantado ahí correría al iniciar sesión."""
    names = ("git.exe", "git.cmd", "git.bat") if os.name == "nt" else ("git",)
    for folder in (env.get("PATH") or "").split(os.pathsep):
        folder = folder.strip('"')
        if not folder or not os.path.isabs(folder):
            continue
        for name in names:
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                return path
    return None


class Git:
    """Comandos de git sobre el clon: ejecutable por ruta absoluta, lista de argumentos (sin shell), stdin
    cerrado, sin ventanas ni preguntas de credenciales, y sin las variables de entorno que desvían un comando a
    otro repo."""

    def __init__(self, ws, env=None, timeout=LOCAL_TIMEOUT):
        self.ws = ws
        self.timeout = timeout
        self.env = dict(os.environ if env is None else env)
        self.exe = find_git(self.env)
        for name in LOCAL_ENV_VARS:
            self.env.pop(name, None)
        self.env["GIT_TERMINAL_PROMPT"] = "0"
        self.env["GCM_INTERACTIVE"] = "never"

    def run(self, *args, timeout=None, kill=True, env=None, capture=True):
        """(código de salida, stdout sin espacios finales). Código None: pasó el tope o git no se pudo lanzar.
        Con kill=False no se mata al pasar el tope (un merge a medias dejaría el árbol peor); con capture=False
        la salida no va a una tubería, que se rompería bajo un hook del clon si este proceso termina antes."""
        if not self.exe:
            return None, ""
        cmd = [self.exe, "-C", self.ws, "-c", "credential.interactive=false"] + list(args)
        kwargs = dict(stdin=subprocess.DEVNULL, stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL, env=self.env if env is None else env)
        if os.name == "nt":
            kwargs["creationflags"] = 0x08000000 | 0x00000200   # CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True                    # su propio grupo: se mata entero al pasar el tope
        try:
            proc = subprocess.Popen(cmd, **kwargs)
        except OSError:
            return None, ""
        try:
            out, _ = proc.communicate(timeout=self.timeout if timeout is None else timeout)
        except subprocess.TimeoutExpired:
            if kill:
                _kill_tree(proc)
                # Sin esperar la salida ni cerrar la tubería (cerrarla espera al hilo que la lee): un nieto que
                # sobreviva (en Windows, el hijo de un guion de shell no siempre cuelga del árbol) la retiene
                # hasta terminar.
                try:
                    proc.wait(timeout=2)
                except Exception:  # noqa: BLE001
                    pass
            return None, ""
        return proc.returncode, (out or b"").decode("utf-8", "replace").rstrip()

    def fetch_env(self):
        """El entorno del fetch: si el dev no trae su propio comando de SSH, `BatchMode` hace que un remoto que
        pediría passphrase falle de inmediato en vez de colgarse hasta el tope."""
        env = dict(self.env)
        if not env.get("GIT_SSH_COMMAND") and not env.get("GIT_SSH"):
            rc, out = self.run("config", "--get", "core.sshCommand")
            if rc != 0 or not out:
                env["GIT_SSH_COMMAND"] = "ssh -o BatchMode=yes"
        return env


def classify(git):
    """El estado del clon sin tocar la red: (estado o None, datos). None = procede el fetch; los datos traen
    `rama`, `remoto`, `ref` y `head`."""
    rc, out = git.run("rev-parse", "--is-inside-work-tree", "--show-cdup", "--absolute-git-dir")
    lines = out.split("\n")
    if rc != 0 or len(lines) != 3 or lines[0] != "true" or not lines[2]:
        return SIN_REPO, {}
    if lines[1]:
        return NO_RAIZ, {}
    gitdir = lines[2]
    rc, branch = git.run("symbolic-ref", "-q", "--short", "HEAD")
    if rc != 0 or not branch:
        return SIN_UPSTREAM, {"rama": "HEAD"}
    rc, head = git.run("rev-parse", "-q", "--verify", "HEAD^{commit}")
    if rc != 0 or not HEX_RE.match(head):
        return SIN_UPSTREAM, {"rama": branch}
    rc1, remote = git.run("config", "--get", "branch.%s.remote" % branch)
    rc2, ref = git.run("config", "--get", "branch.%s.merge" % branch)
    if (rc1 != 0 or rc2 != 0 or not remote or remote == "." or remote.startswith("-")
            or not ref.startswith("refs/heads/")):
        return SIN_UPSTREAM, {"rama": branch}
    for marker in OP_MARKERS:
        if os.path.lexists(os.path.join(gitdir, marker)):
            return EN_CURSO, {}
    return None, {"rama": branch, "remoto": remote, "ref": ref, "head": head}


def arranque_fingerprint():
    """La huella del arranque que el hook inyectaría ahora, con el entorno de este proceso (la misma
    `fingerprint` de las partes), o None si no se pudo calcular."""
    try:
        import importlib.util
        bootstrap_dir = os.path.join(ROOT, "bootstrap")
        spec = importlib.util.spec_from_file_location(
            "neb_bootstrap_context_ws", os.path.join(bootstrap_dir, "neb-bootstrap-context.py"))
        bc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bc)
        asm = bc._load_assembler(bootstrap_dir)
        neb_home = os.path.abspath(bc.resolve_neb_root(ROOT))
        return bc.fingerprint("".join(b[2] for b in bc._blocks(asm, neb_home, bootstrap_dir)))
    except Exception:  # noqa: BLE001 — sin huella el aviso lo dice; no impide el avance
        return None


def sync(ws, env=None, fingerprint=arranque_fingerprint):
    """Clasifica el clon y, si procede, hace el fetch y el fast-forward. Devuelve {"estado": …} con `clave`
    (bloqueos) o `de`, `a`, `huella_de`, `huella_a` (avance)."""
    git = Git(ws, env)
    estado, info = classify(git)
    if estado is not None:
        return {"estado": estado, "clave": info.get("rama", "")}
    head = info["head"]
    rc, _ = git.run("fetch", "--quiet", "--no-tags", "--no-recurse-submodules", info["remoto"], info["ref"],
                    timeout=FETCH_TIMEOUT, env=git.fetch_env())
    if rc != 0:
        return {"estado": FETCH_FALLO, "clave": ""}
    rc, remote_sha = git.run("rev-parse", "-q", "--verify", "FETCH_HEAD^{commit}")
    if rc != 0 or not HEX_RE.match(remote_sha):
        return {"estado": FETCH_FALLO, "clave": ""}
    rc, counts = git.run("rev-list", "--left-right", "--count", "%s...%s" % (head, remote_sha))
    try:
        ahead, behind = (int(n) for n in counts.split())
    except ValueError:
        return {"estado": FETCH_FALLO, "clave": ""}
    if rc != 0:
        return {"estado": FETCH_FALLO, "clave": ""}
    if behind == 0:
        return {"estado": AL_DIA, "clave": ""}
    if ahead > 0:
        return {"estado": DIVERGIDO, "clave": remote_sha}
    # El fetch pudo tardar: si mientras tanto el dev cambió de rama o confirmó algo, el merge movería otra cosa.
    estado, again = classify(git)
    if estado is not None or again["rama"] != info["rama"] or again["head"] != head:
        return {"estado": EN_CURSO, "clave": ""}
    before = fingerprint()
    merged, _ = git.run("merge", "--ff-only", "--quiet", remote_sha, timeout=MERGE_TIMEOUT, kill=False,
                        capture=False)
    rc, now_head = git.run("rev-parse", "-q", "--verify", "HEAD^{commit}")
    if rc == 0 and now_head == remote_sha:        # también si un hook del clon sigue corriendo tras el tope
        return {"estado": AVANZO, "de": head, "a": remote_sha, "huella_de": before, "huella_a": fingerprint()}
    if merged is None or merged == 0 or rc != 0 or now_head != head or not _overlap(git, head, remote_sha):
        # No se sabe cómo quedó, o el merge falló por otra causa (candado del índice, disco, permisos): se
        # recalcula en la siguiente sesión, sin aviso.
        return {"estado": EN_CURSO, "clave": ""}
    return {"estado": CHOCA, "clave": remote_sha}


def _overlap(git, head, remote_sha):
    """¿Lo que llega toca algo que el dev tiene sin confirmar? Cambios a archivos versionados o archivos sin
    versionar, por la misma ruta o por una carpeta que estorba a un archivo (y al revés)."""
    rc1, incoming = git.run("diff", "--name-only", "--no-renames", "-z", head, remote_sha)
    rc2, changed = git.run("diff", "--name-only", "--no-renames", "-z", "HEAD")
    rc3, untracked = git.run("ls-files", "--others", "--exclude-standard", "-z")
    if rc1 != 0 or rc2 != 0 or rc3 != 0:
        return False
    local = [n for n in (changed + "\0" + untracked).split("\0") if n]
    for name in incoming.split("\0"):
        if not name:
            continue
        for mine in local:
            if name == mine or name.startswith(mine + "/") or mine.startswith(name + "/"):
                return True
    return False


# --------------------------------------------------------------------------- worker

def apply_result(state, result, now):
    """Lleva al estado en disco el resultado de una corrida del worker."""
    estado = result["estado"]
    if estado == EN_CURSO:
        return state
    if estado == FETCH_FALLO:
        since = state.setdefault("fetch_falla_desde", time.strftime(STAMP_FMT, time.localtime(now)))
        try:
            days = (now - time.mktime(time.strptime(since, STAMP_FMT))) / 86400.0
        except (TypeError, ValueError, OverflowError):
            state["fetch_falla_desde"], days = time.strftime(STAMP_FMT, time.localtime(now)), 0
        if days >= STALE_DAYS:
            state["bloqueo"] = {"estado": FETCH_FALLO, "clave": ""}
        return state
    state.pop("fetch_falla_desde", None)        # no hubo fetch, o salió bien: la racha de fallas se corta
    if estado == SIN_REPO:
        state.pop("bloqueo", None)              # el bloqueo guardado era de otro clon
        return state
    if estado in (NO_RAIZ, SIN_UPSTREAM):
        state["bloqueo"] = {"estado": estado, "clave": result.get("clave", "")}
        return state
    if estado in (CHOCA, DIVERGIDO):
        state["bloqueo"] = {"estado": estado, "clave": result["clave"]}
        return state
    state.pop("bloqueo", None)
    state.pop("avisado", None)
    if estado == AVANZO:
        previo = state.get("pendiente") if isinstance(state.get("pendiente"), dict) else {}
        state["pendiente"] = {
            "de": previo.get("de") or result["de"],                 # un avance sin avisar se suma al nuevo
            "a": result["a"],
            "huella_de": previo["huella_de"] if "huella_de" in previo else result["huella_de"],
            "huella_a": result["huella_a"],
            "fecha": _today(now),
        }
    return state


def run_worker(home=None, env=None, grace=GRACE, sleep=time.sleep, now=time.time, do_sync=sync):
    """El proceso desacoplado. Devuelve el estado del clon, o None si no corrió (apagado, sin espacio de
    trabajo, otra corrida con el candado, carpeta de estado inservible)."""
    env = os.environ if env is None else env
    ws = env.get("NEB_WORKSPACE")
    if not ws or not os.path.isdir(ws) or not enabled(home, env):
        return None
    if grace > 0:
        sleep(grace)
    try:
        fd = take_lock(home, env)
    except (OSError, ValueError):
        return None
    if fd is None:
        return None
    try:
        state = load_state(home, env)
        save_state(state, home, env)               # si el estado no se puede escribir, no se mueve el clon
        result = do_sync(ws, env)
        state = apply_result(state, result, now())
        for attempt in range(SAVE_TRIES):
            try:
                save_state(state, home, env)
                break
            except OSError:
                # El clon ya pudo moverse: un archivo retenido un instante (p. ej. por el antivirus en Windows)
                # no debe costar el aviso. Agotados los intentos, el avance queda sin aviso.
                if attempt == SAVE_TRIES - 1:
                    raise
                sleep(SAVE_PAUSE)
        return result["estado"]
    except (OSError, ValueError):
        return None
    finally:
        _guided.unlock(fd)


def spawn_worker(home=None, env=None):
    """Lanza el worker desacoplado: sobrevive a la entrada y al fin de la sesión (supuesto R40 de
    methodology/platform-assumptions.md). Su directorio de trabajo es la carpeta de estado, no el de la sesión."""
    cmd = [sys.executable, os.path.join(ROOT, "bootstrap", "neb-workspace-sync.py"), "worker"]
    kwargs = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                  cwd=state_folder(home, env), env=dict(os.environ if env is None else env), close_fds=True)
    if os.name == "nt":
        kwargs["creationflags"] = 0x00000008 | 0x00000200       # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    subprocess.Popen(cmd, **kwargs)


# --------------------------------------------------------------------------- avisos

def _advance_facts(ws, pend, env):
    """(commits o None, llegó no-.md, llegó .md de skills/agents/commands, datos completos). Lee de git lo que
    trajo `de..a`; los nombres de archivo solo se clasifican, no salen de aquí."""
    git = Git(ws, env, timeout=ENTRY_TIMEOUT)
    git.env["GIT_NO_LAZY_FETCH"] = "1"          # la entrada no toca la red, tampoco en un clon parcial
    rc, out = git.run("rev-list", "--count", "%s..%s" % (pend["de"], pend["a"]))
    count = int(out) if rc == 0 and out.isdigit() else None
    if rc is None:                              # git colgado: una sola espera, no dos
        return count, False, False, False
    rc, out = git.run("diff", "--raw", "--no-renames", "--no-abbrev", "-z", pend["de"], pend["a"])
    if rc != 0:
        return count, False, False, False
    no_md = instr = False
    tokens = out.split("\0")
    for meta, name in zip(tokens[0::2], tokens[1::2]):      # «:modo modo hash hash letra», ruta
        fields = meta.split()
        parts = name.lower().split("/")
        if not name.lower().endswith(".md") or (len(fields) > 1 and fields[1] in LINK_MODES):
            no_md = True
        elif parts[-1] in INSTRUCTION_FILES or any(part in INSTRUCTION_DIRS for part in parts[:-1]):
            instr = True
    return count, no_md, instr, count is not None


def advance_notice(ws, pend, env=None):
    """El aviso de un avance. `pend` viene de `load_state`, que ya descartó lo que no tiene la forma esperada."""
    count, no_md, instr, complete = _advance_facts(ws, pend, env)
    sin_huella = pend.get("huella_de") is None or pend.get("huella_a") is None
    arranque = not sin_huella and pend["huella_de"] != pend["huella_a"]
    que = "%d commit%s" % (count, "" if count == 1 else "s") if count is not None else "commits"
    trajo = []
    if arranque:
        trajo.append("cambió el arranque del espacio de trabajo (las instrucciones de esta sesión ya son las nuevas)")
    if sin_huella:
        trajo.append("no se pudo comparar el arranque del espacio de trabajo de antes y de después")
    if instr:
        trajo.append("llegaron cambios a skills, agentes, comandos o instrucciones de Claude (`CLAUDE.md`, `.claude/`)")
    if no_md:
        trajo.append("llegaron archivos que no son `.md` (guiones o hooks que pueden correr en esta máquina)")
    if not complete:
        trajo.append("no se pudo leer del clon qué archivos cambiaron")
    text = "el clon del espacio de trabajo avanzó solo %s (`%s` → `%s`, %s)" % (
        que, pend["de"][:8], pend["a"][:8], pend.get("fecha") or "fecha sin registrar")
    if trajo:
        return HEADER + TELL + text[0].upper() + text[1:] + ": " + "; ".join(trajo) + ". " + OFF + "\n"
    return HEADER + text + "; solo trajo documentos `.md` fuera del arranque. Es contexto: no hace falta decírselo al dev.\n"


BLOCK_TEXT = {
    NO_RAIZ: "`NEB_WORKSPACE` no es la raíz de un repo de git (es una subcarpeta de otro): Neb no lo actualiza solo",
    SIN_UPSTREAM: ("el clon del espacio de trabajo está en una rama sin upstream o con `HEAD` desacoplado: Neb no "
                   "lo actualiza solo mientras siga así"),
    FETCH_FALLO: ("el clon del espacio de trabajo lleva %d días o más sin poder consultar su remoto (red, "
                  "credenciales o la rama remota ya no existe): lo que el equipo publicó no está llegando"
                  % STALE_DAYS),
    CHOCA: ("el remoto del espacio de trabajo tiene commits nuevos que tocan archivos con cambios locales sin "
            "confirmar: el clon no avanzó y no se tocó nada"),
    DIVERGIDO: ("el clon del espacio de trabajo tiene commits locales sin publicar y el remoto tiene otros nuevos: "
                "no se puede avanzar solo; hace falta un `git pull` a mano (rebase o merge)"),
}


def block_notice(bloqueo):
    text = BLOCK_TEXT[bloqueo["estado"]]
    return HEADER + TELL + text[0].upper() + text[1:] + ". Este aviso no se repite mientras el estado no cambie.\n"


def presentation_notice():
    return (HEADER + TELL + "Desde Neb 8.18.0, al iniciar sesión Neb mantiene al día el clon del espacio de "
            "trabajo (`NEB_WORKSPACE`) en segundo plano: `git fetch` de la rama actual y `git merge --ff-only`, "
            "sin esperar a la sesión; lo que llega rige desde la sesión siguiente, que recibe un aviso. No toca un "
            "clon con commits locales sin publicar ni cambios locales que choquen, y los hooks de git del clon "
            "corren como en un `git pull` manual. " + OFF + "\n")


# --------------------------------------------------------------------------- entrada

def al_iniciar(home=None, env=None, spawn=spawn_worker, now=time.time, skip=False):
    """La entrada de SessionStart. Devuelve el texto por emitir ('' si nada). `skip` = subsesión interna o
    proyecto con `neb: skip` (lo decide quien llama, con el módulo del arranque)."""
    env = os.environ if env is None else env
    ws = env.get("NEB_WORKSPACE")
    if skip or not ws or not os.path.isdir(ws) or not enabled(home, env):
        return ""
    ws = os.path.abspath(ws)        # el worker corre en otra carpeta: una ruta relativa le nombraría otro lugar
    env = dict(env, NEB_WORKSPACE=ws)

    def launch():
        try:
            spawn(home, env)
        except Exception:  # noqa: BLE001 — sin worker esta sesión; los avisos ya guardados salen igual
            pass
    try:
        fd = take_lock(home, env)
    except (OSError, ValueError):
        return ""                   # sin carpeta de estado usable no corre nada (la migración avisa de la carpeta)
    if fd is None:
        launch()                    # un worker trabaja ahora: los avisos salen en la siguiente sesión
        return ""
    texts = []
    try:
        state = load_state(home, env)
        pres = state.get("presentado")
        if not (pres and neb_paths.same_path(pres["ruta"], ws)):
            if pres:                # otra ruta: lo guardado era del clon anterior
                for name in ("pendiente", "bloqueo", "avisado", "fetch_falla_desde"):
                    state.pop(name, None)
            texts.append(presentation_notice())
            state["presentado"] = {"ruta": ws, "fecha": _today(now())}
        if "pendiente" in state:
            texts.append(advance_notice(ws, state.pop("pendiente"), env))
        bloqueo = state.get("bloqueo")
        if bloqueo and bloqueo != state.get("avisado"):
            texts.append(block_notice(bloqueo))
            state["avisado"] = bloqueo
        if texts:
            save_state(state, home, env)
    except (OSError, ValueError):
        return ""                   # sin poder guardar el estado no se avisa ni se lanza: se reintenta al iniciar
    finally:
        _guided.unlock(fd)
    launch()
    return "".join(texts)
