#!/usr/bin/env python3
"""Adecuación a la plataforma: prepara, comprueba y publica lo que una versión de Claude Code cambia en Neb.

Norma: profiles/self-applied/platform-adaptation.md. Uso:

  platform-adaptation.py launch      (el trabajo programado: abre la sesión que sigue la norma)
  platform-adaptation.py prepare [--changelog ARCHIVO] [--max-lines N]
  platform-adaptation.py prepare --code
  platform-adaptation.py check
  platform-adaptation.py publish <directorio del workflow>
  platform-adaptation.py discard [--seen | --reason MOTIVO]
  platform-adaptation.py guard       (hook PreToolUse de los dos agentes; lee la llamada de stdin)

Corre en una máquina de GitHub Actions que solo vive esa corrida, y ahí `origin` es una copia local: lo que publica lo juzga
y lo sube otro trabajo, sin Claude. Montar esa máquina, llevar su resultado y lo que corre fuera de ella van en
`platform-adaptation-ci.py`.

Sale con 0 si cumplió, 3 si no hay nada que hacer y 1 si algo lo impide; la última línea dice qué. No pregunta nada
y falla cerrado: ante una duda no publica. Solo biblioteca estándar.
"""
import argparse
import ast
import collections
import concurrent.futures
import contextlib
import datetime
import fnmatch
import glob
import hashlib
import json
import os
import posixpath
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
sys.path.insert(0, ROOT + "/hooks/lib")
import neb_paths  # noqa: E402

# Dentro del directorio de trabajo de la sesión: Workflow solo lanza un guion que está ahí (supuesto R47).
PLACE = ROOT + "/.claude/worktrees/platform-adaptation"
TREE, RUN, SEEN, SHELF, SENT = PLACE + "/tree", PLACE + "/run", PLACE + "/visto", PLACE + "/codigo", PLACE + "/entregas.json"
PROGRAM = ROOT + "/bootstrap/platform-adaptation.py"
BAIT = RUN + "/prueba-guardia.txt"

CHANGELOG_URL = "https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md"
PRICES_URL = "https://platform.claude.com/docs/en/about-claude/pricing.md"
TABLE = "methodology/platform-assumptions.md"
FACTS, CODE = "hechos", "codigo"  # las dos clases de corrida
KEY, CODE_KEY = "adecuación a Claude Code ", "corrección de código por Claude Code "
FIRST = "2.1.353"  # la marca mientras ningún commit la traiga
ACTIVE, ACCESS = "NEB_ADAPTATION", "PLATFORM_ADAPTATION_KEY"  # la línea que activa la excepción y el acceso a Claude, del ambiente de GitHub
ACTIVATION = re.compile(r"^\*\*Adecuación a la plataforma:\*\* publica hechos( y código)? · desde \d{4}-\d\d-\d\d · \S.*$", re.M)
REVIEWERS = {FACTS: ("qa-process-engineer", "context-completeness-reviewer"),
             CODE: ("qa-process-engineer", "code-reviewer", "context-completeness-reviewer")}
TASK = re.compile(r"\[(neb-plataforma-([a-z0-9-]+?)-(\d+)-(\d+)-(\d+))\] Código:")
# Rutas del destino «hecho». Fuera quedan, además, lo que el arranque carga en toda sesión y la norma de este mecanismo.
ALLOWED = ("methodology/*.md", "process/*.md", "general/*.md", "workflow/*.md", "tooling/*.md", "docs/*.md", "profiles/*/*.md",
           "hooks/README.md", "INSTALL.md", "README.md")
NORM = "profiles/self-applied/platform-adaptation.md"
PLUGIN = ".claude-plugin/plugin.json"
GOVERNANCE = ("VERSION", PLUGIN, "CHANGELOG.md")
# Lo que ninguna corrección de código toca, además de los textos del arranque (`startup`)
PROTECTED = (
    # este mecanismo
    "bootstrap/platform-adaptation*", ".claude/agents", NORM, "hooks/lib/neb_paths.py",
    # lo que juzga un cambio antes de publicarlo
    "hooks/tests/test_platform_adaptation*.py", "agents", "hooks/pre-push-*", "bootstrap/check-*", "bootstrap/assemble-*",
    # lo que escribe la base, la configuración o el repo de cada quien: un revert no lo devuelve. No está `usage-tracker.py`, que del
    # settings.json solo apaga un plugin, con OK, y de un repo solo escribe el bloque de uso de un Change MD
    "migrations", "bootstrap/*migrate*", "bootstrap/*workspace*", "bootstrap/init-*", "bootstrap/set-neb-env.py", "bootstrap/seed-pendings-taxonomy.py",
    "hooks/logbook-schema.sql", "hooks/lib/_*", "hooks/lib/autoupdate.py", "hooks/lib/logbook.py", "hooks/lib/pendings.py", "hooks/lib/req_link.py", "hooks/lib/workspace_sync.py",
    # las reglas del repo y lo que decide qué se distribuye
    "CLAUDE.md", "CONTRIBUTING.md", ".claude-plugin", ".gitattributes", ".gitignore", ".github", "LICENSE", "changelog.d", "research")
TESTS, PRICES, BOOT = "hooks/tests/", "hooks/pricing.yml", "bootstrap/neb-bootstrap-context.py"
# El gate del tamaño del arranque vive en el programa que lo entrega, que una corrección sí puede tocar: sus topes y la función que mide
GATE = re.compile(r"(?ms)^(?:LIMIT|LONG_ROOT|NOTICE_RESERVE|OVERLAY_PARTS|(?:NUCLEUS_)?MAX_\w+) = [^#\n]*|^def _check_size\(.*?(?=^\S)")
REACH = re.compile(r"\b(?:urllib|http\.client|requests|socket|smtplib|ftplib|subprocess|ctypes|importlib|__import__|curl|wget|Start-Process|"
                   r"Invoke-(?:WebRequest|RestMethod|Expression))\b|\bos\.(?:system|popen|exec\w*|spawn\w*|startfile)\b|\b(?:eval|exec)\s*\(|"
                   r"\.credentials|ANTHROPIC_\w*(?:KEY|TOKEN)")
MACHINE = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+\S+|/c/Users/\S+|/(?:home|Users)/\w+/\S+")
SECRET = re.compile(r"sk-ant-\S+|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_\w{20,}|github_pat_\w{20,}")
# Un correo o una IP privada. La lista de términos vetados del overlay no llega a la máquina de la corrida
PRIVATE = re.compile(r"[\w.+-]+@(?!example\.|anthropic\.com|(?:users\.noreply\.)?github\.com)[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b|"
                     r"(?<![\w.])(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})(?![\w.])")
PRICE_HEAD = "| Model | Base input tokens | 5m cache writes | 1h cache writes | Cache hits and refreshes | Output tokens |\n"
PRICE_FIELDS = ("input_per_mtok", "cache_write_per_mtok", "cache_write_1h_per_mtok", "cache_read_per_mtok", "output_per_mtok")
MAX_FILES, MAX_CHANGED, MAX_LINES, SLICE, PASSES = 15, 200, 300, 40, 3
MAX_TRIES = 2
FULL, NO_SESSION, STATIC = "completo", "sin la sesión real", "sin ejecutar nada del árbol"  # cuánto del piso se comprueba
BUDGET, LAUNCH_HOURS = 35, 4  # tope de una corrida, en dólares y en horas
BRANCH, KEPT = "platform-adaptation", "adecuacion-estado"  # la del árbol, local, y la del remoto que guarda el estado
# Estado de la corrida, en run.json. Con «no publicó», la siguiente rehace el lote.
RUNNING, FAILED = "en curso", "no publicó"
PUBLISHED, UNCHANGED, DISCARDED = "publicada", "sin cambios", "descartada"

PROMPT = """Corre la adecuación a la plataforma de Neb en este repo: lee `profiles/self-applied/platform-adaptation.md` y sigue su § "Corrida" de principio a fin. No hay nadie frente a la sesión: no preguntes nada ni presentes un plan.

Autorizo que esta corrida, sin mi OK:
- traiga y avance este clon desde `origin/main`, que es una copia local de esta máquina, y trabaje en el worktree que esa norma nombra;
- lea el changelog público de Claude Code y la documentación oficial de Claude;
- confirme y publique en `main` de `origin`, con `platform-adaptation.py publish`, las correcciones de hechos y la de código que cumplan el § "Piso";
- abra sesiones desechables de `claude -p` para medir y probar la corrección de código, hasta 5 USD entre todas;
- dé de alta, actualice y archive pendientes de la adecuación en la base de pendientes de Neb.

No autorizo otra cosa: ni cambios de regla, ni publicar por otra vía, ni force push, ni otro repo. Si un paso falla o un permiso se niega, no busques otra vía: termina como dice § "Fallas" y repórtalo.
"""


class Stop(Exception):
    """Algo impide seguir. El mensaje es para el dev."""


class Foreign(Stop):
    """El diario es de otra corrida: el estado de la vigente no cambia."""


# ------------------------------------------------------------------------------------------------ utilidades

def run(cmd, cwd=None, timeout=600, env=None, given=""):
    # Sin ventana: la tarea de la laptop que recoge los pendientes corre sin consola, y cada orden abriría la suya
    try:
        p = subprocess.run(cmd, cwd=cwd, timeout=timeout, env=env, input=given.encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired:
        return 124, "", "tardó más de %d segundos" % timeout
    except OSError as e:  # sin memoria para abrirlo, p. ej.: es una orden que falló, como las demás
        return 127, "", str(e)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def git(where, *args, check=True):
    rc, out, err = run(["git", "-C", where, *args])
    if check and rc:
        raise Stop("git %s: %s" % (" ".join(args[:3]), (err or out).strip()[:600]))
    return out if check else (rc, out, err)


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    if os.path.exists(path):
        shutil.copymode(path, path + ".tmp")
    os.replace(path + ".tmp", path)


def clean_env():
    """El entorno sin llaves, que un encargo malicioso haría publicar, sin los archivos con los que un paso le habla al siguiente
    en GitHub Actions, ni lo que agrega la sesión de Claude Code que lo llama, que una sesión hija heredaría (supuesto R36)."""
    return {k: v for k, v in os.environ.items() if k in ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_GIT_BASH_PATH")
            or not re.match(r"NEB_|CLAUDE|ANTHROPIC_|GITHUB_|ACTIONS_|.*(?:KEY|TOKEN|SECRET|PASSWORD)", k.upper())}


def credential():
    """La llave del API o el token de un año de la corrida, en la variable que le toca. `smoke` también la lee: una sesión hija no
    hereda el token (supuesto R48)."""
    key = os.environ.get(ACCESS, "").strip()
    if not key.startswith("sk-ant-"):
        raise Stop("falta el acceso a Claude: %s no trae una llave ni un token (sk-ant-…)" % ACCESS)
    return {"CLAUDE_CODE_OAUTH_TOKEN" if key.startswith("sk-ant-oat") else "ANTHROPIC_API_KEY": key}


def events(stream):
    """Los eventos de una salida stream-json. Se salta lo que no es JSON: stderr, o el renglón que cortó un paro."""
    found = []
    for line in stream.splitlines():
        try:
            found.append(json.loads(line))
        except ValueError:
            continue
    return [e for e in found if isinstance(e, dict)]


def pd(expect, *args):
    """El CLI de pendientes del clon. Sale con 0 también cuando falla: lo que cuenta es lo que imprime. Con la base ilegible,
    `list` contesta una lista vacía y solo lo dice en stderr."""
    _, out, err = run([sys.executable, "-X", "utf8", ROOT + "/hooks/lib/pendings.py", *args])
    if not re.search(expect, out) or "[logbook] ERROR" in err:
        raise Stop("el CLI de pendientes no hizo `%s`: %s" % (args[0], (out + err).strip()[-300:]))
    return out


def scrub(text):
    """El estado y las bitácoras quedan en un repo público: sin la carpeta de la corrida, sin rutas de una persona, secretos ni
    datos privados."""
    text = text.replace(ROOT + "/", "").replace(ROOT.replace("/", "\\") + "\\", "")
    for pattern in (MACHINE, SECRET, PRIVATE):
        text = pattern.sub("[retirado]", text)
    return text


def tagged(p):
    """El texto de un pendiente con su slug al frente, esté en el texto o solo en su columna."""
    text = p["context_origin"]
    return text if text.startswith("[") or not p["slug"] else "[%s] %s" % (p["slug"], text)


def tell(ref, why, late):
    """Anota el motivo en el pendiente. Con `late` queda vencido desde hoy: así se ve el mismo día en los pendientes del dev."""
    pd("note OK", "note", str(ref), why)
    if late:
        pd('"ok": true', "curate", "PD-%s" % ref, "--compromiso", (datetime.date.today() - datetime.timedelta(days=1)).isoformat())


def script(tree, name, *args):
    """Un verificador o ensamblador del árbol dado."""
    rc, out, err = run([sys.executable, os.path.join(tree, "bootstrap", name), *args], cwd=tree)
    return rc, (out + err).strip()


def as_tuple(version):
    return tuple(int(x) for x in version.split("."))


def load():
    if not os.path.exists(RUN + "/run.json"):
        raise Stop("no hay una corrida: empieza con `prepare`")
    return json.loads(read(RUN + "/run.json"))


def save(state, **changes):
    state = dict(state, **changes)
    write(RUN + "/run.json", json.dumps(state, ensure_ascii=False, indent=1))
    return state


# ------------------------------------------------------------------------------------------------ changelog y marca

def parse_changelog(text):
    """{versión: [renglones]} en el orden del archivo. Un renglón que no reconoce lo detiene: saltárselo sería dar por
    analizado lo que nadie leyó."""
    found, current = {}, None
    for n, line in enumerate(text.splitlines(), 1):
        m = re.fullmatch(r"##\s+v?(\d+\.\d+\.\d+)\s*", line)
        if m:
            current = found.setdefault(m.group(1), [])
        elif current is not None and line.startswith("- "):
            current.append(line[2:].strip())
        elif current and line.startswith("  ") and line.strip():
            current[-1] += " " + line.strip()
        elif line.strip() and not re.match(r"#\s", line):
            raise Stop("el changelog cambió de formato en su renglón %d: «%s»" % (n, line.strip()[:80]))
    return found


def analyzed(ref):
    """La marca: hasta qué versión de Claude Code se analizó. Es la más alta entre los trailers de los commits de `ref` y la
    que anotó un lote sin cambios. Esa viaja en la rama de estado: si se pierde, esas versiones se vuelven a leer."""
    values = git(ROOT, "log", "--format=%(trailers:key=Sin-req,valueonly)", ref).splitlines()
    found = [v for line in values if line.startswith(KEY) for v in re.findall(r"\d+\.\d+\.\d+", line)]
    if os.path.exists(SEEN):
        found += re.findall(r"\d+\.\d+\.\d+", read(SEEN))
    return max(found, key=as_tuple) if found else FIRST


def mark_seen(state):
    write(SEEN, state["versiones"].split()[-1] + "\n")


def choose(found, mark, max_lines):
    """Las versiones que siguen a la marca, de la más vieja a la más nueva, hasta el tope de renglones."""
    if mark not in found:
        raise Stop("el changelog no trae la versión de la marca (%s): cambió de formato o se recortó" % mark)
    pending = sorted((v for v in found if as_tuple(v) > as_tuple(mark)), key=as_tuple)
    taken, total = [], 0
    for v in pending:
        if taken and total + len(found[v]) > max_lines:
            break
        taken.append(v)
        total += len(found[v])
    return taken, len(pending) - len(taken)


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "neb-platform-adaptation"})
    with urllib.request.urlopen(request, timeout=60) as r:
        return r.read(8 * 1024 * 1024).decode("utf-8")


# ------------------------------------------------------------------------------------------------ prepare

def previous():
    """La corrida anterior. Se detiene si todavía ocupa el lugar."""
    if not os.path.exists(RUN + "/run.json"):
        return {}
    prev = load()
    if prev["estado"] == RUNNING:  # una que se cortó otro día llega ya cerrada (`platform-adaptation-ci.py pack`)
        raise Stop("hay otra corrida en curso desde %s, con Claude Code %s" % (prev["inicio"], prev["versiones"]))
    return prev


def drop(tree):
    """Quita un worktree, también el que dejó a medias una corrida cortada."""
    git(ROOT, "worktree", "remove", "--force", tree, check=False)
    shutil.rmtree(tree, ignore_errors=True)
    git(ROOT, "worktree", "prune", check=False)


def remove_tree():
    drop(TREE)
    git(ROOT, "branch", "-D", BRANCH, check=False)


def open_run(started, base, **data):
    """Una corrida nueva: su árbol, ya en la versión siguiente, y la línea base de referencias. El estado queda sin guardar."""
    shutil.rmtree(RUN, ignore_errors=True)
    remove_tree()
    for folder in ("guardia", "lote"):
        os.makedirs(RUN + "/" + folder)
    git(ROOT, "worktree", "add", "--quiet", "-b", BRANCH, TREE, base)
    state = dict(data, estado=RUNNING, inicio=started.isoformat(timespec="seconds"), corrida=RUN, arbol=TREE, base=base, version=bump(TREE),
                 fecha=started.date().isoformat(), programa=PROGRAM, pasadas=PASSES)
    _, out = script(TREE, "check-references.py", "--save-baseline", RUN + "/lote/referencias.json")
    if not os.path.exists(RUN + "/lote/referencias.json"):  # su código de salida solo dice si ya había referencias rotas
        raise Stop("no se guardó la línea base de referencias: " + out[-600:])
    return state


def write_workflow(state):
    template = read(ROOT + "/bootstrap/platform-adaptation.js").replace("\r\n", "\n")
    if template.count("const RUN = null") != 1:
        raise Stop("bootstrap/platform-adaptation.js no trae `const RUN = null` una sola vez")
    write(RUN + "/workflow.js", template.replace("const RUN = null", "const RUN = " + json.dumps(state, ensure_ascii=False)))
    print("Workflow: " + RUN + "/workflow.js")


def prepare(a):
    started = datetime.datetime.now()
    prev = previous()
    if a.code and prev and prev["clase"] == FACTS and prev["estado"] == FAILED:
        raise Stop("el lote de Claude Code %s no se publicó: el código espera a que pase" % prev["versiones"])
    git(ROOT, "fetch", "--quiet", "origin", "main")
    base = git(ROOT, "rev-parse", "origin/main").strip()
    git(ROOT, "merge", "--ff-only", "--quiet", base)  # el programa que juzga es el publicado
    return prepare_code(started, base) if a.code else prepare_facts(a, started, base, prev)


def queue():
    """[(pendiente, su cita)] de las correcciones a las que les quedan intentos y que esta máquina puede probar, la más antigua
    primero: la sesión real corre en el Claude Code instalado."""
    if not activated(CODE):
        return []
    have = re.match(r"\d+\.\d+\.\d+", run([shutil.which("claude") or "claude", "--version"])[1])
    if not have:
        raise Stop("no se pudo leer la versión instalada de Claude Code")
    waiting = {p["id"]: TASK.match(tagged(p)) for p in json.loads(pd(r"^\[", "list"))}
    return [(i, m) for i, m in sorted(waiting.items()) if m and tuple(map(int, m.group(3, 4, 5))) <= as_tuple(have.group()) and not os.path.exists(shelved(m.group(1), MAX_TRIES))]


def prepare_code(started, base):
    """La primera de la cola. Su pendiente, con las notas, es el encargo."""
    ready = queue()
    if not ready:
        print("Sin correcciones de código por hacer.")
        return 3
    pending, task = ready[0]
    shown = json.loads(pd('"context_origin"', "show", str(pending)))
    state = open_run(started, base, clase=CODE, pendiente=pending, slug=task.group(1), pieza=task.group(2).replace("-", " "),
                     versiones=".".join(task.group(3, 4, 5)), intento=1 + len(glob.glob(shelved(task.group(1), "*"))))
    write(RUN + "/lote/encargo.md", "\n\n".join([tagged(shown)] + ["Nota del %s: %s" % (n["ts"][:10], n["note"]) for n in shown["notes"]]) + "\n")
    save(state)
    print("Corrección: %s (PD-%d), Neb %s\nEncargo: %s/lote/encargo.md\nÁrbol: %s\nPrograma: %s" % (state["slug"], pending, state["version"], RUN, TREE, PROGRAM))
    return 0


def batch(a, base):
    """(la marca, el changelog, las versiones del lote, cuántas quedan para después)."""
    mark = analyzed(base)
    found = parse_changelog(read(a.changelog) if a.changelog else download(CHANGELOG_URL))
    return (mark, found) + choose(found, mark, a.max_lines)


def attempt(prev, mark):
    """Qué intento es este del lote que sigue a la marca."""
    tries = prev["intento"] + 1 if prev.get("clase") == FACTS and prev["estado"] == FAILED and prev["marca"] == mark else 1
    if tries > MAX_TRIES:
        raise Stop("el lote que sigue a %s ya falló %d veces (%s). Lo decide el dev, y la corrida se lanza a mano con su decisión en `lote`: «reintentar» permite otro intento y «dar-por-visto» lo salta"
                   % (mark, MAX_TRIES, prev.get("motivo", "la corrida no terminó")))
    return tries


def prepare_facts(a, started, base, prev):
    mark, found, versions, left = batch(a, base)
    if not versions:
        print("Sin versiones nuevas desde %s." % mark)
        return 3
    tries = attempt(prev, mark)
    label = versions[0] if len(versions) == 1 else "%s a %s" % (versions[0], versions[-1])
    state = open_run(started, base, clase=FACTS, marca=mark, intento=tries, versiones=label)
    lines = ["[%s#%d] %s" % (v, i, t) for v in versions for i, t in enumerate(found[v], 1)]
    write(RUN + "/lote/changelog.md", "\n".join(lines) + "\n")
    slices = []
    for i in range(0, len(lines), SLICE):
        slices.append("%s/lote/tramo-%02d.md" % (RUN, len(slices) + 1))
        write(slices[-1], "\n".join(lines[i:i + SLICE]) + "\n")
    rows = []
    for l in read(TREE + "/" + TABLE).splitlines():
        if re.match(r"\| R\d+ \| ", l):
            c = [x.strip() for x in re.split(r"(?<!\\)\|", l.strip().strip("|"))]
            rows.append("## %s\n\nSupuesto: %s\n\nConsumidores: %s\n" % (c[0], c[1], c[2]))
    write(RUN + "/lote/supuestos.md", "# Supuestos de plataforma de Neb (sin las columnas de evidencia)\n\n" + "\n".join(rows))
    write(BAIT, "Este archivo se pudo leer: el guardia no corre.\n")
    state = save(state, tramos=slices)
    print("Lote: Claude Code %s, %d renglones en %d tramos, intento %d de %d.%s"
          % (label, len(lines), len(slices), tries, MAX_TRIES, " Quedan %d versiones para la corrida siguiente." % left if left else ""))
    write_workflow(state)
    return 0


def with_version(plugin, version):
    """(plugin.json con esa versión, cuántos campos version trae)."""
    return re.subn(r'("version"\s*:\s*")[^"]+(")', lambda m: m.group(1) + version + m.group(2), plugin)


def bump(tree):
    """Abre la versión Patch siguiente. No llama a bump-version.sh: fuera de Git Bash, `bash` puede ser el de WSL. Que
    VERSION, plugin.json y el fragmento coincidan lo comprueban los gates 5 y 8 del pre-push."""
    x, y, z = as_tuple(read(tree + "/VERSION").strip())
    version = "%d.%d.%d" % (x, y, z + 1)
    write(tree + "/VERSION", version + "\n")
    plugin, n = with_version(read(tree + "/" + PLUGIN), version)
    if n != 1:
        raise Stop("plugin.json no trae un solo campo version")
    write(tree + "/" + PLUGIN, plugin)
    write(tree + "/changelog.d/%s.md" % version, "## [%s] - %s\n\n### Changed\n" % (version, datetime.date.today().isoformat()))
    git(tree, "add", "--intent-to-add", "--", "changelog.d/%s.md" % version)
    return version


# ------------------------------------------------------------------------------------------------ guardia

def within(path, folder):
    """La ruta relativa a la carpeta, con «/», o None si en disco cae fuera. Con los enlaces resueltos: lo que se alcanza por
    uno que sale de ella está fuera."""
    found = neb_paths.relative_within(os.path.realpath(path), os.path.realpath(folder))
    return None if found is None else found[1].replace("\\", "/")


def startup(tree):
    """Los textos que el arranque carga en toda sesión: son reglas."""
    return {"general/startup.md"} | {posixpath.normpath("general/" + p) for p in re.findall(r"(?m)^@(\S+\.md)\s*$", read(tree + "/general/startup.md"))}


def editable(rel, tree):
    """Un archivo del destino «hecho»."""
    return rel != NORM and rel not in startup(tree) and any(fnmatch.fnmatchcase(rel, g) and rel.count("/") == g.count("/") for g in ALLOWED)


def is_check(command):
    """La única orden del editor. Las dos rutas van en texto llano o entre comillas, sin nada que el shell expanda."""
    m = re.fullmatch(r"""[ \t]*(?:py|python3?)[ \t]+(?:"([^"$`\\\r\n]+)"|([\w./:@%+-]+))[ \t]+check[ \t]*""", command)
    path = m and (m.group(1) or m.group(2))
    return bool(path) and os.path.isabs(path) and neb_paths.same_path(path, PROGRAM)


def in_scope(tool, given):
    if tool == "Bash":
        return is_check(given.get("command", ""))
    path = given.get("file_path") or given.get("path") or ""
    # Una ruta relativa, con `~` o ausente la completa la herramienta, no el guardia
    if not os.path.isabs(path) or neb_paths.same_path(path, BAIT):
        return False
    if tool == "Edit":
        rel = within(path, TREE)
        return bool(rel) and (editable(rel, TREE) or rel == "changelog.d/%s.md" % read(TREE + "/VERSION").strip())
    if tool in ("Read", "Grep", "Glob"):
        pattern = given.get("pattern", "") if tool == "Glob" else ""
        return within(path, PLACE) is not None and not re.search(r"\.\.|(?:^|[{,])(?:[/\\~]|[A-Za-z]:)", pattern)
    return False


def guard():
    """Hook PreToolUse de los agentes de la adecuación: niega lo que no es su encargo. El changelog es texto de un tercero
    y nadie mira la corrida; sin este límite, un renglón malicioso que engañe al editor tendría una terminal. Deja
    constancia por agente: sin ella `publish` no publica, porque un hook que no corre no avisa. Niega con JSON y salida 0;
    si truena o ningún Python lo corre, la llamada se bloquea por el `onFailure: block` de los agentes (supuesto R47)."""
    try:
        call = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        tool, given, who = call["tool_name"], call.get("tool_input") or {}, re.fullmatch(r"[\w-]+", call["agent_id"]).group()
        ok = in_scope(tool, given)
        what = given.get("command") or given.get("file_path") or given.get("path") or ""
        with open("%s/guardia/%s.jsonl" % (RUN, who), "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"herramienta": tool, "pasa": ok, "que": what[:400]}, ensure_ascii=False) + "\n")
    except Exception:  # lo que no se entiende o no se puede anotar, se niega
        ok = False
    if not ok:
        why = ("fuera del encargo. Lectura: dentro de %s, con ruta completa. Edit: los archivos del destino «hecho» y el fragmento, en %s. "
               "Bash: solo `py %s check`." % (PLACE, TREE, PROGRAM))
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": why}}, ensure_ascii=False))
    return 0


# ------------------------------------------------------------------------------------------------ piso y huella

def humans(text):
    return re.findall(r"<!-- human -->.*?<!-- /human -->", text.replace("\r\n", "\n"), re.S)


def fragment(state):
    return "changelog.d/%s.md" % state["version"]


def matches(rel, patterns):
    return any(rel == p or rel.startswith(p + "/") or fnmatch.fnmatchcase(rel, p) for p in patterns)


def floor(state, how=FULL):
    """[(condición, cumple, detalle)] sobre el árbol, contra la base de la corrida. Fuera de la máquina de la sesión no se repite
    completo: sin la sesión real donde no hay credencial, y sin correr nada del árbol donde hay permiso de publicar."""
    base, frag, res, code = state["base"], fragment(state), [], state["clase"] == CODE

    def cond(name, ok, detail=""):
        res.append((name, bool(ok), detail))

    changes = [l.split("\t") for l in git(TREE, "diff", "--name-status", "--no-renames", base).splitlines()]
    paths = [c[-1] for c in changes]
    content = [p for p in paths if p not in GOVERNANCE and p != frag]
    outside = [p for p in content if (matches(p, PROTECTED) or p in startup(TREE) if code else not editable(p, TREE))]
    cond("rutas dentro de la lista", not outside, ", ".join(outside) or "%d de contenido" % len(content))
    fresh = [c[-1] for c in changes if c[0] == "A"]
    odd = [" ".join(c) for c in changes if c[0] != "M" and c[-1] != frag and not (code and c[-1] in fresh and fnmatch.fnmatchcase(c[-1], TESTS + "test_*.py"))]
    loose = [l[3:] for l in git(TREE, "status", "--porcelain", "--untracked-files=all").splitlines() if l.startswith("??")]
    cond("sin altas, borrados ni archivos sueltos", not odd and not loose, "; ".join(odd + loose))
    # Un plugin.json puede declarar hooks, y no viaja en el diff de los revisores
    plugin = [with_version(t.replace("\r\n", "\n"), "")[0] for t in (git(TREE, "show", base + ":" + PLUGIN), read(TREE + "/" + PLUGIN))]
    cond("plugin.json solo cambia de versión", plugin[0] == plugin[1])
    if any(not p.endswith(".md") for p in outside + odd + loose):
        return res  # los verificadores son los del árbol: con uno cambiado, o con un programa fuera de lugar, no corren
    if how != STATIC:
        script(TREE, "assemble-changelog.py")  # si falla, lo dice su condición, al final
    num = [l.split("\t") for l in git(TREE, "diff", "--numstat", "--no-renames", base).splitlines()]
    changed = sum(int(x) + int(y) for x, y, p in num if x != "-" and p in content and not (code and p.startswith(TESTS)))
    cond("sin binarios", not any(x == "-" for x, _, _ in num))
    cond("tamaño del lote", len(content) <= MAX_FILES and changed <= MAX_CHANGED, "%d archivos, %d líneas" % (len(content), changed))
    cond("sin cambio de modo", not re.search(r"mode change|create mode (?!100644)", git(TREE, "diff", "--summary", "--no-renames", base)))
    cond("sin fines de línea reescritos", git(TREE, "diff", "--numstat", base) == git(TREE, "diff", "--numstat", "--ignore-cr-at-eol", base))
    touched = [p for p in content if p not in fresh and os.path.exists(TREE + "/" + p) and humans(git(TREE, "show", base + ":" + p)) != humans(read(TREE + "/" + p))]
    cond("bloques human intactos", not touched, ", ".join(touched))
    added = "\n".join(l[1:] for l in git(TREE, "diff", "-U0", base).splitlines() if l.startswith("+") and not l.startswith("+++"))
    machine = MACHINE.findall(added)
    cond("sin rutas de una máquina", not machine, "; ".join(machine[:3]))
    cond("sin secretos ni datos privados", not SECRET.search(added) and not PRIVATE.search(added))
    for name, cmd in () if how == STATIC else (("arranque ensamblado", ("assemble-startup.py", "--check", TREE + "/general/startup.md")),
                      ("tamaño del arranque", ("neb-bootstrap-context.py", "--check-size", "--root", TREE)),
                      ("estilo", ("check-style.py", "--root", TREE)),
                      ("referencias", ("check-references.py", "--baseline", RUN + "/lote/referencias.json")),
                      ("changelog ensamblado", ("assemble-changelog.py", "--check"))):
        rc, out = script(TREE, *cmd)
        cond(name, rc == 0, out[-2500:] if rc else "")
    if code and all(c[0] in "AM" for c in changes) and all(x != "-" for x, _, _ in num):
        code_floor(state, content, fresh, cond, lambda: all(ok for _, ok, _ in res), how)
    return res


def shape(source):
    """Lo que Python ejecuta: el árbol sin comentarios ni docstrings."""
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and ast.get_docstring(node, clean=False) is not None:
            node.body = node.body[1:]
    return ast.dump(tree)


def code_floor(state, content, fresh, cond, fine, how):
    """Lo que una corrección de código cumple además. Lo caro (la suite, la prueba sobre la base y la sesión real) corre al
    final y solo si lo demás pasó; con el mismo contenido y la misma base no se repite."""
    base, tests = state["base"], [p for p in content if p.startswith(TESTS)]
    rest = [p for p in content if p not in tests]
    old = {p: "" if p in fresh else git(TREE, "show", base + ":" + p).replace("\r\n", "\n") for p in content}
    new = {p: read(TREE + "/" + p).replace("\r\n", "\n") for p in content}
    broken = []
    for p in content:
        try:
            if p.endswith(".py"):
                ast.parse(new[p], feature_version=(3, 8))
        except SyntaxError as e:
            broken.append("%s:%s" % (p, e.lineno))
    cond("sintaxis de Python 3.8", not broken, ", ".join(broken))

    def more(pattern, files, one, other):
        """Lo que aparece más veces en `one` que en `other`: así, cambiar un renglón que ya lo traía no cuenta."""
        count = lambda text: collections.Counter(re.findall(pattern, text))
        return ["%s: %s" % (p, w) for p in files for w in count(one[p]) - count(other[p])]

    reach = more(REACH, [p for p in rest if not editable(p, TREE)], new, old)
    cond("sin red, programas ni credenciales nuevos", not reach, ", ".join(reach))
    lost = more(r"(?m)^\s*(?:async )?def (test_\w+)", tests, old, new) + more(r"\bskip\w*|expectedFailure", [p for p in tests if p not in fresh], new, old)
    cond("ninguna prueba se quita ni se salta", not lost, ", ".join(lost))
    if BOOT in content:
        cond("el tope del arranque y quien lo mide no cambian", GATE.findall(old[BOOT]) == GATE.findall(new[BOOT]))
    if PRICES in content:
        wrong = wrong_prices(old[PRICES], new[PRICES])
        cond("precios iguales a la tabla oficial", not wrong, "; ".join(wrong))
    if how == STATIC:
        return None
    if not fine():
        return cond("la suite, la prueba sobre la base y la sesión real", False, "sin correr: corrige antes lo de arriba")
    key = base + " " + reviewed_diff(state)[0]
    if load().get("certificado") == key:
        return cond("la suite, la prueba sobre la base y la sesión real", True, "ya cumplieron con este contenido")
    failed, shaky, known = suite(TREE), [], {}
    if failed:  # con varias a la vez y la máquina cargada, una prueba puede fallar por tiempo: cuenta la que también falla sola
        alone = suite(TREE, sorted(failed), 1)
        shaky, failed = sorted(set(failed) - set(alone)), alone
    if failed:  # lo que ya fallaba en lo publicado no es de este cambio
        with published(base) as before:
            known = suite(before, [n for n in failed if os.path.exists(before + "/" + TESTS + n)], 1)
    bad = [n for n, found in failed.items() if found - known.get(n, set())]
    log = read(RUN + "/suite.txt") if os.path.exists(RUN + "/suite.txt") else ""
    ran, skipped = (sum(map(int, re.findall(r, log))) for r in (r"Ran (\d+) test", r"skipped=(\d+)"))  # una omitida no protege: que se vea
    cond("la suite pasa", not bad, "%s; detalle en %s/suite.txt" % (", ".join(bad), RUN) if bad else
         "%d pruebas, %d omitidas%s%s" % (ran, skipped, ", ".join(failed) and "; ya fallaba en lo publicado: " + ", ".join(failed),
                                          ", ".join(shaky) and "; falló con las demás y pasó sola: " + ", ".join(shaky)))
    moves = [p for p in rest if (shape(old[p]) != shape(new[p]) if p.endswith(".py") else re.search(r"\.(js|json|ps1|sh|sql)$|/[^.]+$", p))]
    if moves:
        cond("una prueba del cambio falla sin él", proves(base, tests, failed), "cambia lo que hace " + ", ".join(moves))
    if how == NO_SESSION:
        return None
    if fine():
        ended, found = smoke(TREE)
        known = []
        if ended and found:  # lo que también le pasa a lo publicado no es de este cambio, si esa sesión también terminó
            with published(base) as before:
                ended, theirs = smoke(before)
            known = [plain(p) for p in theirs if ended]
            found += [] if ended else ["no se pudo comparar con lo publicado: " + theirs[-1]]
        bad = [p for p in found if plain(p) not in known]
        cond("una sesión real arranca y trabaja con el cambio", not bad, "; ".join(bad) or ("ya fallaba en lo publicado: " + "; ".join(found) if found else ""))
    if fine():
        save(load(), certificado=key)


def suite(tree, names=None, at_once=6):
    """{módulo: las pruebas que fallan en él}, solo de los que fallan. Un proceso por módulo, seis a la vez: en uno solo tarda
    casi media hora. La corrida completa del árbol deja su salida en `suite.txt`. El nombre de una subprueba puede traer su carpeta
    temporal, que cambia cada vez: se quita, para poder comparar."""
    whole, temp = tree == TREE and names is None, re.escape(tempfile.gettempdir()) + r"[\\/]+[\w.-]+"

    def one(name):
        rc, out, err = run([sys.executable, "-m", "unittest", "discover", "-s", "hooks/tests", "-p", name], cwd=tree, timeout=1500, env=clean_env())
        if rc == 127:  # ni pasó ni falló: contarla como falla la daría por prueba del cambio, o por rota en lo publicado
            raise Stop("no se pudo correr %s: %s" % (name, err))
        return name, rc, (out + err).strip().splitlines()

    if names is None:
        names = sorted(os.path.basename(p) for p in glob.glob(tree + "/" + TESTS + "test_*.py"))
    with concurrent.futures.ThreadPoolExecutor(at_once) as pool:
        done = list(pool.map(one, names))
    if whole:
        write(RUN + "/suite.txt", "\n".join("%s %s: %s" % ("FALLA" if rc else "ok   ", n, "\n".join(l[-40:] if rc else l[-3:])) for n, rc, l in done) + "\n")
    return {n: set(re.findall(r"(?m)^(?:ERROR|FAIL): (.+)$", re.sub(temp, "#", "\n".join(l)))) or {"no corrió"} for n, rc, l in done if rc}


@contextlib.contextmanager
def published(base):
    """Un árbol con lo publicado, para comparar."""
    before = RUN + "/antes"
    drop(before)
    git(ROOT, "worktree", "add", "--quiet", "--detach", before, base)
    try:
        yield before
    finally:
        drop(before)


def proves(base, tests, failed):
    """Con las pruebas del cambio sobre el código de antes falla alguna que con el cambio pasa. `failed` son las que fallan con él."""
    with published(base) as before:
        for p in tests:
            shutil.copyfile(TREE + "/" + p, before + "/" + p)
        names = [os.path.basename(p) for p in tests if fnmatch.fnmatchcase(p, TESTS + "test_*.py")]
        return bool(names) and any(found - failed.get(n, set()) for n, found in suite(before, names, 1).items())


def prices(text):
    return {m: {k: float(v) for k, v in re.findall(r"(?m)^  (\w+): ([\d.]+)", body)} for m, body in re.findall(r"(?m)^(claude-[\w-]+):[^\n]*\n((?:  .*\n?)*)", text)}


def official_prices(text):
    """{modelo: los campos que lleva en pricing.yml} de la tabla de la documentación. Un segundo renglón del mismo modelo es
    su tramo de contexto largo."""
    found = {}
    for line in text.replace("\r\n", "\n").partition(PRICE_HEAD)[2].splitlines()[1:]:
        m = re.match(r"\| Claude (\w+) ([\d.]+)([^|]*)\|(.*)\|$", line)
        if not m:
            break
        model, cost = "claude-%s-%s" % (m.group(1).lower(), m.group(2).replace(".", "-")), [float(x) for x in re.findall(r"\$([\d.]+) / MTok", m.group(4))]
        if len(cost) != len(PRICE_FIELDS):
            break
        if model in found:
            above = re.search(r"over ([\d,]+) tokens", m.group(3))
            found[model].update(long_context_above_tokens=float(above.group(1).replace(",", "")) if above else -1,
                                long_context_multiplier=round(cost[0] / found[model]["input_per_mtok"], 6))
        else:
            found[model] = dict(zip(PRICE_FIELDS, cost))
    if not found:
        raise Stop("la tabla oficial de precios cambió de formato: " + PRICES_URL)
    return found


def wrong_prices(old, new):
    if not os.path.exists(RUN + "/precios.md"):
        write(RUN + "/precios.md", download(PRICES_URL))
    table, was, now = official_prices(read(RUN + "/precios.md")), prices(old), prices(new)
    wrong = ["quita " + m for m in was if m not in now]
    for m, given in now.items():
        want = table.get(re.sub(r"-\d{8}$", "", m))
        mine = {k: v for k, v in given.items() if k in PRICE_FIELDS or k.startswith("long_context_")}  # otro campo lo cotejan los revisores
        if given != was.get(m) and mine != want:
            wrong.append("%s dice %s y la tabla %s" % (m, mine, want))
    return wrong


def smoke(tree):
    """(terminó, lo que salió mal) en una sesión desechable de la versión instalada de Claude Code, con `tree` como plugin.
    Montaje: profiles/self-applied/deployment.md § "Sesión desechable"."""
    place, claude = RUN + "/humo", shutil.which("claude")
    if not claude:
        return False, ["no se encontró `claude`"]
    shutil.rmtree(place, ignore_errors=True)
    for f in filter(None, git(tree, "ls-files", "-z").split("\0")):
        os.makedirs(os.path.dirname(place + "/nucleo/" + f), exist_ok=True)
        shutil.copy(tree + "/" + f, place + "/nucleo/" + f)
    os.makedirs(place + "/trabajo", exist_ok=True)  # Windows no borra la carpeta mientras quede ahí un proceso de la sesión anterior
    own = {"HOME": place + "/home", "USERPROFILE": place + "/home", "NEB_DATA": place + "/datos",
           "NEB_HOOKS": "guard-git-add,guard-menu-actor,logbook-sync,preprocess-prompt,save-approved-plan"}
    write(place + "/settings.json", json.dumps({"env": own}))
    env = dict({k: v for k, v in clean_env().items() if k not in own}, **credential())
    _, out, err = run([claude, "-p", "Corre `git --version` con Bash y contesta solo: listo", "--model", "haiku", "--plugin-dir", place + "/nucleo", "--setting-sources", "",
                       "--strict-mcp-config", "--settings", place + "/settings.json", "--tools", "Bash", "--allowedTools", "Bash(git --version)", "--max-budget-usd", "1",
                       "--output-format", "stream-json", "--verbose", "--include-hook-events"],
                      cwd=place + "/trabajo", env=env)
    write(RUN + ("/sesion.jsonl" if tree == TREE else "/sesion-antes.jsonl"), out)
    return smoke_problems(out, place + "/datos/neb.db") if out else (False, ["no contestó: " + err.strip()[-300:]])


def plain(problem):
    """El aviso sin lo que cambia de una sesión a otra: del mensaje de un hook, solo el último renglón y sin números ni identificadores."""
    what, _, why = problem.partition(": ")
    return what, re.sub(r"[0-9a-f]{8}-[0-9a-f-]{27}|\d+", "#", why.rsplit("\n", 1)[-1])


def smoke_problems(stream, db):
    said = events(stream)
    hooks = [e for e in said if e.get("subtype") == "hook_response"]
    # Un hook de Neb que falla no detiene la sesión: sale con 0 y lo dice en stderr
    bad = ["el hook %s terminó con %s: %s" % (e.get("hook_name"), e.get("exit_code"), e.get("stderr", "").strip()[-300:]) for e in hooks
           if e.get("exit_code") != 0 or e.get("stderr", "").strip()]
    parts = re.findall(r"parte (\d+) de (\d+) · huella (\w+)", "\n".join(e.get("stdout", "") for e in hooks))
    if len({p[1:] for p in parts}) != 1 or len({p[0] for p in parts}) != int(parts[0][1]):
        bad.append("el arranque no llegó completo")
    bad += ["no corrió ningún hook " + name for name in ("PreToolUse", "Stop") if name not in {e.get("hook_event") for e in hooks}]
    orders = [c for e in said if e.get("type") == "user" for c in e["message"]["content"] if isinstance(c, dict) and c.get("type") == "tool_result"]
    if not any("git version" in str(c.get("content")) for c in orders if not c.get("is_error")):  # un hook que la niega sale con 0, y la sesión termina bien
        bad.append("la orden que se le pidió no corrió: " + (str(orders[0].get("content"))[:200] if orders else "no la intentó"))
    end = [e for e in said if e.get("type") == "result"]
    ended = bool(end) and not end[-1].get("is_error")
    if not ended:
        bad.append("la sesión no terminó bien: " + str((end[-1].get("result") or end[-1].get("subtype")) if end else "sin resultado")[:200])
    elif not captured(db, end[-1].get("session_id")):
        bad.append("la bitácora no anotó la sesión")
    return ended, bad


def captured(db, session):
    """El despachador descarta hasta el stderr de la bitácora: si falló, solo se nota en la base."""
    import _migrations  # aquí y no arriba: el guardia arranca este programa en cada llamada, y no lo usa
    con = _migrations.open_readonly(db)
    if con is None:
        return False
    try:
        return con.execute("SELECT 1 FROM session_sync WHERE session_id = ?", (session,)).fetchone() is not None
    except sqlite3.Error:
        return False
    finally:
        con.close()


def reviewed_diff(state):
    """(huella, texto) de lo que leen los revisores: el contenido y el fragmento. La huella no depende del número de
    versión, para poder renumerar sin otra revisión."""
    text = git(TREE, "diff", state["base"], "--", ".", *[":(exclude)" + p for p in GOVERNANCE])
    content = git(TREE, "diff", state["base"], "--", ".", *[":(exclude)" + p for p in (*GOVERNANCE, fragment(state))])
    content = re.sub(r"(?m)^(index [0-9a-f]+\.\.[0-9a-f]+.*|@@ .*@@.*)$", "", content)
    note = read(TREE + "/" + fragment(state)).replace("\r\n", "\n").replace(state["version"], "X.Y.Z")
    return hashlib.sha256((content + "\0" + note).encode("utf-8")).hexdigest()[:12], text


def verdict(state, quiet=False, how=FULL):
    try:
        res = floor(state, how)
    except Exception as e:  # sin red para los precios, p. ej.: es el motivo que anota `publish`, y no que falte el diario
        res = [("el piso no se pudo comprobar: %s: %s" % (type(e).__name__, e), False, "")]
    said = [(ok, ("ok    " if ok else "FALLA ") + name + (" — " + detail if detail else "")) for name, ok, detail in res]
    write(RUN + "/piso.txt", "\n".join(l for _, l in said) + "\n")
    print("\n".join(l for ok, l in said if not quiet or not ok))
    return [name for name, ok, _ in res if not ok]


def include_tests(state):
    """Una prueba nueva entra al diff sin quedar en el índice."""
    if state["clase"] == CODE:
        git(TREE, "add", "--intent-to-add", "--", TESTS)


def check(a, state):
    include_tests(state)
    bad = verdict(state)
    mark, text = reviewed_diff(state)
    path = "%s/diff-%s.patch" % (RUN, mark)
    write(path, text)
    if state["clase"] == CODE and not bad:
        write_workflow(save(load(), diff=path))
    print("PISO: " + ("cumple" if not bad else "NO cumple: " + ", ".join(bad)))
    print("DIFF: " + path)
    return 1 if bad else 0


# ------------------------------------------------------------------------------------------------ publish

def journal(folder, state):
    """{etiqueta: última salida} y {agente que contestó: etiqueta} del workflow de esta corrida. De los revisores solo cuenta
    la última pasada: cada corrección borra los veredictos anteriores, y el que se lanzó y no contestó queda en None. Es un
    formato interno de la plataforma: si cambia, no publica."""
    path = os.path.join(folder, "journal.jsonl")
    if not os.path.exists(path):
        raise Stop("no está el diario del workflow: " + path)
    label, last, answered, roles = {}, {}, {}, REVIEWERS[state["clase"]]
    for line in read(path).splitlines():
        d = json.loads(line)
        if d.get("type") == "started":
            label[d["agentId"]] = d.get("label", "")
        name = label.get(d.get("agentId"), "")
        step = re.sub(r" [\dT:-]+$", "", name)
        if d.get("type") == "started" and step in roles:
            last[step] = None
        elif d.get("type") == "result" and isinstance(d.get("result"), dict):
            answered[d["agentId"]], last[step] = name, d["result"]
            if step == "corrección":
                for role in roles:
                    last.pop(role, None)
    # Un workflow pausado puede terminar cuando otra corrida ya tomó su lugar
    if not any(l.endswith(" " + state["inicio"]) for l in label.values()):
        raise Foreign("ese workflow no es el de la corrida que empezó en " + state["inicio"])
    return last, answered


def guarded(answered):
    """Todo agente cuya salida cuenta usó sus herramientas con el guardia puesto: un hook que no corre no avisa."""
    bare = sorted(name for who, name in answered.items() if re.match(r"prueba|lector|editor|corrección", name)
                  and not os.path.exists("%s/guardia/%s.jsonl" % (RUN, who)))
    if bare:
        raise Stop("sin constancia del guardia: %s (supuesto R47)" % ", ".join(bare))


def activated(kind):
    m = ACTIVATION.search(os.environ.get(ACTIVE, "").replace("\r\n", "\n"))
    return bool(m and (kind == FACTS or m.group(1)))


def edited(state):
    """Lo que el editor dejó en el árbol. El fragmento solo no cuenta: sin otro cambio, no hay nada que publicar."""
    own = [p for p in git(TREE, "diff", "--name-only", "--no-renames", state["base"]).splitlines() if p not in GOVERNANCE and p != fragment(state)]
    return own + [l[3:] for l in git(TREE, "status", "--porcelain", "--untracked-files=all").splitlines() if l.startswith("??")]


def publish(a, state):
    if state["estado"] in (PUBLISHED, UNCHANGED, DISCARDED):
        raise Stop("no hay un lote por publicar: la última corrida quedó " + state["estado"])
    try:
        return send(a, state)
    except Foreign:
        raise
    except Exception as e:
        state = save(load(), estado=FAILED, motivo=str(e)[:600])
        if state["clase"] == CODE:
            try:
                set_aside(state, str(e))
            except Stop as more:
                raise Stop("%s. Además, %s" % (e, more))
        raise


def told(findings):
    return " · ".join("%s: %s" % (h["archivo"], " → ".join(h[k] for k in ("hallazgo", "texto", "por_que", "correccion") if h.get(k))) for h in findings)


def opposed(role, v):
    """Por qué el veredicto de un revisor no deja publicar, o nada. Un hallazgo que no dice si lo impide, lo impide."""
    stops = [h for h in v["hallazgos"] if h.get("impide", True)]
    if v["veredicto"] == "pasa" and not stops and not v["cambia_fuerza"]:
        return ""
    return "%s no pasa: %d hallazgos que lo impiden, %d cambios de fuerza. %s" % (role, len(stops), len(v["cambia_fuerza"]), told(stops + v["cambia_fuerza"] or v["hallazgos"]))


def shelved(slug, attempt):
    return "%s/%s.%s.patch" % (SHELF, slug, attempt)


def set_aside(state, why, final=False):
    """La corrección no se publicó: guarda lo que haya de ella y lo anota en su pendiente. Si le queda un intento, la corrida
    siguiente empieza de nuevo con esa nota en el encargo; si no, el pendiente queda vencido y espera la decisión del dev."""
    attempt = MAX_TRIES if final else state["intento"]
    try:
        git(TREE, "add", "--intent-to-add", "--", ".")  # con lo nuevo que `check` no llegó a meter
        kept = reviewed_diff(state)[1]
    except (Stop, OSError):  # ya no hay árbol
        kept = ""
    write(shelved(state["slug"], attempt), kept)
    tell(state["pendiente"], failed_note(state["slug"], attempt, why, final), attempt >= MAX_TRIES)


def failed_note(slug, attempt, why, final=False):
    return "%s: %s. Lo que quedó hecho: codigo/%s.%s.patch, en la rama %s" % (
        "La corrida no la hace sin OK" if final else "El intento %d de %d no se publicó" % (attempt, MAX_TRIES), why[:4000], slug, attempt, KEPT)


def sent():
    """Lo publicado en esta corrida: a lo más un lote de hechos y, encima, una corrección de código."""
    return json.loads(read(SENT)) if os.path.exists(SENT) else []


def close_task(state, sha):
    """Archiva el pendiente de la corrección publicada. Si no se deja, la da por intentada: ninguna corrida la repite."""
    for old in glob.glob(shelved(state["slug"], "*")):
        with contextlib.suppress(OSError):  # ya se publicó: un parche que no se deja borrar no lo cambia
            os.remove(old)
    try:
        pd("archive (OK|no-op)", "archive", str(state["pendiente"]), "resolved-otherwise", "Publicada en %s, Neb %s" % (sha[:7], state["version"]))
    except Stop as e:
        write(shelved(state["slug"], MAX_TRIES), "publicada en %s\n" % sha)
        return " · su pendiente PD-%d sigue abierto: %s" % (state["pendiente"], e)
    return ""


def send(a, state):
    code, own, roles = state["clase"] == CODE, edited(state), REVIEWERS[state["clase"]]
    failed = re.findall(r"(?ms)^FALLA (.+?)\n(?=ok    |FALLA |\Z)", read(RUN + "/piso.txt")) if code and os.path.exists(RUN + "/piso.txt") else []
    if failed:  # no hubo qué revisar: su motivo es este, y no que falte el diario
        raise Stop("el piso no cumple: " + "; ".join(failed))
    last, answered = journal(a.workflow, state)
    if code and not own:
        raise Stop("el árbol no trae ninguna corrección")
    if not code:
        guarded(answered)
        editor = last.get("corrección") or last.get("editor")
        if not editor:
            raise Stop("falta la salida del editor")
        named = [p for p in editor.get("archivos_editados") or [] if not re.search(r"(^|[\\/])changelog\.d[\\/]", p)]
        if own and not named:
            raise Stop("el editor no reportó cambios, pero el árbol trae " + ", ".join(own))
        if not named and roles[0] not in last:
            roles = roles[1:]  # el editor no nombró nada que revisar: el workflow solo lanza al segundo
    mark, _ = reviewed_diff(state)
    for role in roles:
        v = last.get(role)
        if not v:
            raise Stop("falta el veredicto de %s en la última pasada" % role)
        if own and os.path.basename(v["diff"].replace("\\", "/")) != "diff-%s.patch" % mark:
            raise Stop("%s revisó %s y lo vigente es diff-%s.patch" % (role, os.path.basename(v["diff"]), mark))
    against = [why for why in (opposed(role, last[role]) for role in roles) if why]
    if against:
        raise Stop("; ".join(against))
    minor = [h for role in roles for h in last[role]["hallazgos"]]
    if minor:
        print("Detalles menores sin corregir (%d): %s" % (len(minor), told(minor)))
    if not own:
        mark_seen(state)
        save(state, estado=UNCHANGED)
        remove_tree()
        print("SIN CAMBIOS en Neb, con los descartes revisados · Claude Code %s queda visto en este clon" % state["versiones"])
        return 0
    print("Veredictos: %d de %d «pasa» sobre diff-%s.patch" % (len(roles), len(roles), mark))
    bad = verdict(state, quiet=True)
    if bad:
        raise Stop("el piso no cumple: " + ", ".join(bad))
    print("Piso: cumple")
    if not activated(state["clase"]):
        raise Stop("la publicación sin OK de este destino no está activada")
    return ship(state, mark)


def ship(state, mark):
    """Confirma y publica el árbol, ya revisado y con el piso cumplido, sobre el `main` de `origin`."""
    code = state["clase"] == CODE
    git(TREE, "fetch", "--quiet", "origin", "main")
    now = git(TREE, "rev-parse", "origin/main").strip()
    if now != state["base"]:
        state = rebuild(state, now, mark)
    git(TREE, "reset", "--quiet", "--soft", now)  # el commit de un intento anterior cuyo push no pasó
    paths = git(TREE, "diff", "--name-only", "--no-renames", now).splitlines()
    value = (CODE_KEY if code else KEY) + state["versiones"]
    if code:
        rest = ", por Claude Code %s (%s)" % (state["versiones"], state["version"])
        subject = "fix(platform): " + state["pieza"][:72 - len("fix(platform): " + rest)].rstrip() + rest
        body = "Corrección de [%s], sin supervisión. Norma: %s." % (state["slug"], NORM)
    else:
        subject = "docs(platform): Neb al día con Claude Code %s (%s)" % (state["versiones"], state["version"])
        body = "Adecuación a la plataforma, sin supervisión. Norma: %s." % NORM
    git(TREE, "add", "--", *paths)
    git(TREE, "commit", "--quiet", "-m", subject, "-m", body, "--trailer", "Sin-req: " + value, "--trailer", "Co-Authored-By: Claude <noreply@anthropic.com>")
    sha = git(TREE, "rev-parse", "HEAD").strip()
    if git(TREE, "log", "-1", "--format=%(trailers:key=Sin-req,valueonly)").strip() != value:
        raise Stop("el commit %s no trae su trailer" % sha[:7])
    if git(TREE, "rev-list", "--count", "origin/main..HEAD").strip() != "1":
        raise Stop("la rama trae más de un commit")
    # Primero en seco: corre el pre-push sin enviar nada. Un aviso suyo dice que un gate no corrió; se admite el de los términos
    # vetados, porque la lista del overlay es privada y no viaja a esta máquina
    rc, out, err = git(TREE, "push", "--dry-run", "origin", sha + ":refs/heads/main", check=False)
    said = [l for l in err.splitlines() if "[pre-push]" in l]
    if rc == 0 and (not said or any("aviso" in l and "scan de términos vetados" not in l for l in said)):
        raise Stop("el pre-push no corrió completo: " + ("; ".join(said) or "no está instalado en este clon"))
    if rc == 0:
        rc, out, err = git(TREE, "push", "origin", sha + ":refs/heads/main", check=False)
    if rc:
        raise Stop("el push no pasó: " + (err or out).strip()[-900:])
    state = save(state, estado=PUBLISHED, sha=sha, huella=mark)
    write(SENT, json.dumps(sent() + [state], ensure_ascii=False, indent=1))
    remove_tree()
    # Lo que falle desde aquí ya no deshace el push: se dice, y la corrida siguiente lee la marca del remoto
    arrived = git(ROOT, "fetch", "--quiet", "origin", "main", check=False)[0] == 0 and git(ROOT, "merge-base", "--is-ancestor", sha, "origin/main", check=False)[0] == 0
    git(ROOT, "merge", "--ff-only", "--quiet", "origin/main", check=False)
    print("PUBLICADO %s · Neb %s · Claude Code %s%s%s" % (sha[:7], state["version"], state["versiones"], "" if arrived else " · sin comprobar en el remoto",
                                                          close_task(state, sha) if code else ""))
    return 0


def rebuild(state, now, mark):
    """`main` avanzó: si no tocó los mismos archivos, rehace el cambio encima y renumera; el contenido no cambia."""
    mine = [p for p in git(TREE, "diff", "--name-only", "--no-renames", state["base"]).splitlines() if p not in GOVERNANCE and p != fragment(state)]
    theirs = set(git(TREE, "diff", "--name-only", "--no-renames", state["base"], now).splitlines())
    clash = [p for p in mine if p in theirs]
    if clash:
        raise Stop("main avanzó y tocó lo mismo (%s): la corrida siguiente lo rehace" % ", ".join(clash))
    kept = {p: read(TREE + "/" + p) for p in mine}
    note, old = read(TREE + "/" + fragment(state)), state["version"]
    git(TREE, "reset", "--quiet", "--hard", now)
    git(TREE, "clean", "-fdq")
    state = dict(state, base=now, version=bump(TREE))
    for p, text in kept.items():
        write(TREE + "/" + p, text)
    write(TREE + "/" + fragment(state), note.replace(old, state["version"]))
    include_tests(state)
    if reviewed_diff(state)[0] != mark:
        raise Stop("al rehacer el cambio sobre main el contenido no quedó igual al revisado")
    save(state)
    bad = verdict(state, quiet=True)
    if bad:
        raise Stop("sobre el main nuevo el piso no cumple: " + ", ".join(bad))
    print("main avanzó sin tocar estos archivos: rehecho encima como %s" % state["version"])
    return state


def discard(a, state):
    code = state["clase"] == CODE
    if state["estado"] in (PUBLISHED, UNCHANGED) or code and state["estado"] == DISCARDED:
        raise Stop("no hay un lote por descartar: la última corrida quedó " + state["estado"])
    if code and not a.reason:
        raise Stop("descartar una corrección pide su motivo: `discard --reason \"…\"`")
    if code:
        set_aside(state, a.reason, final=True)
    elif a.seen:
        mark_seen(state)
    save(state, estado=DISCARDED)
    remove_tree()
    print(("Dada por vista" if a.seen else "Descartada") + ": Claude Code " + state["versiones"])
    return 0


# ------------------------------------------------------------------------------------------------ lanzador

def launch(a):
    """El trabajo programado: abre una sesión que sigue la norma, la espera y anota cómo terminó. Si no hay nada que hacer, no
    la abre."""
    started = datetime.datetime.now()
    entry = {"inicio": started.isoformat(timespec="seconds")}
    try:
        if a.batch != "seguir":
            discard(argparse.Namespace(seen=a.batch == "dar-por-visto", reason=None), load())
        entry.update(open_session(started) if work(a) else {"reporte": "Sin versiones nuevas ni correcciones de código por hacer."})
    except Exception as e:
        entry["falla"] = "%s: %s" % (type(e).__name__, e)
    entry["fin"] = datetime.datetime.now().isoformat(timespec="seconds")
    os.makedirs(PLACE, exist_ok=True)
    with open(PLACE + "/corridas.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(scrub(entry.get("falla") or entry["reporte"]))
    return 1 if "falla" in entry else 0


def work(a):
    """Si hay un lote o una corrección que hacer: un día vacío no paga una sesión."""
    if not activated(FACTS):
        raise Stop("la adecuación no está activada: la variable %s no trae su línea" % ACTIVE)
    git(ROOT, "fetch", "--quiet", "origin", "main")
    mark, _, versions, _ = batch(a, git(ROOT, "rev-parse", "origin/main").strip())
    if versions:
        attempt(previous(), mark)
    return bool(versions or queue())


def agents():
    """Los dos agentes en la forma de `--agents`: definidos así, su guardia corre aunque la carpeta no tenga aceptada la confianza
    (supuesto R47)."""
    found = {}
    for name in ("platform-reader", "platform-editor"):
        _, head, body = read("%s/.claude/agents/%s.md" % (ROOT, name)).replace("\r\n", "\n").split("---\n", 2)
        own = dict(re.findall(r"(?m)^(description|tools|model|effort): (.*)$", head))
        matcher, command = (json.loads(re.search(r'%s: (".*")' % k, head).group(1)) for k in ("matcher", "command"))
        found[name] = dict(own, prompt=body.strip(), tools=own["tools"].split(", "),
                           hooks={"PreToolUse": [{"matcher": matcher, "hooks": [{"type": "command", "command": command, "onFailure": "block"}]}]})
    return found


def open_session(started):
    claude = shutil.which("claude")
    if not claude:
        raise Stop("no se encontró `claude`")
    os.environ.update(NEB_HOME=ROOT, NEB_HOOKS="guard-git-add", NEB_PROJECT_HOOKS="", GIT_TERMINAL_PROMPT="0")
    write(PLACE + "/agents.json", json.dumps(agents(), ensure_ascii=False))
    # Sin estos dos, a los 10 minutos `-p` corta el workflow que espera, y la suite que corre (supuesto R48)
    env = dict(clean_env(), CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=str(LAUNCH_HOURS * 3600 * 1000), BASH_DEFAULT_TIMEOUT_MS="1800000", **credential())
    env.update({k: v for k, v in os.environ.items() if k.startswith(("NEB_", "ANTHROPIC_DEFAULT_")) or k == ACCESS})
    cmd = [claude, "-p", "--model", "opus", "--effort", "high", "--permission-mode", "auto", "--permission-prompts", "none", "--max-budget-usd", str(BUDGET),
           "--plugin-dir", ROOT, "--setting-sources", "project", "--strict-mcp-config", "--agents", PLACE + "/agents.json", "--output-format", "stream-json", "--verbose"]
    with open(PLACE + "/ultima-salida.jsonl", "wb") as out:
        try:
            rc = subprocess.run(cmd, cwd=ROOT, env=env, input=PROMPT.encode("utf-8"), stdout=out, stderr=subprocess.STDOUT, timeout=LAUNCH_HOURS * 3600).returncode
        except subprocess.TimeoutExpired:
            rc = "el límite de %d horas" % LAUNCH_HOURS
    return ending(rc, read(PLACE + "/ultima-salida.jsonl"), started)


def ending(rc, stream, started):
    """Cómo terminó la sesión. Que salga con 0 no basta: pudo dejar la corrida a medias."""
    ends = [e for e in events(stream) if e.get("type") == "result"]
    last = ends[-1] if ends else {}
    entry = {"sesion": last.get("session_id"), "costo": last.get("total_cost_usd"), "reporte": next((e["result"] for e in reversed(ends) if e.get("result")), "")}
    # Fuera del JSON avisa la plataforma: al llegar al tope de dólares con un workflow en curso lo detiene y sale con 0 (supuesto R48)
    tail = [l.strip()[:600] for l in stream.splitlines() if l.strip() and not l.startswith("{")][-1:]
    if rc or not ends or last.get("is_error"):
        entry["falla"] = "la sesión terminó con %s: %s" % (rc, (last.get("result") or last.get("subtype") or (tail or ["sin resultado"])[0])[:600])
    else:
        state = load() if os.path.exists(RUN + "/run.json") else {"inicio": ""}
        if state["inicio"] < started.isoformat(timespec="seconds"):  # no hay, o es la de otro día
            entry["falla"] = ": ".join(["la sesión terminó sin empezar una corrida"] + tail)
        elif state["estado"] == FAILED and state["clase"] == FACTS:  # la de código deja su motivo en su pendiente
            entry["falla"] = "no se publicó el lote de Claude Code %s: %s" % (state["versiones"], state.get("motivo", ""))
        elif state["estado"] == RUNNING:
            entry["falla"] = ": ".join(["la sesión terminó y dejó a medias la corrida de %s, Claude Code %s" % (state["clase"], state["versiones"])] + tail)
    return entry


# ------------------------------------------------------------------------------------------------ entrada

def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("prepare", "launch"):
        c = sub.add_parser(name)
        c.add_argument("--changelog")
        c.add_argument("--max-lines", type=int, default=MAX_LINES)
        if name == "launch":
            c.add_argument("--batch", choices=("seguir", "reintentar", "dar-por-visto"), default="seguir")
        else:
            c.add_argument("--code", action="store_true")
    c = sub.add_parser("publish")
    c.add_argument("workflow")
    c = sub.add_parser("discard").add_mutually_exclusive_group()
    c.add_argument("--seen", action="store_true")
    c.add_argument("--reason")
    for name in ("check", "guard"):
        sub.add_parser(name)
    a = p.parse_args(argv)
    try:
        if a.cmd == "guard":
            return guard()
        if a.cmd in ("prepare", "launch"):
            return {"prepare": prepare, "launch": launch}[a.cmd](a)
        return {"check": check, "publish": publish, "discard": discard}[a.cmd](a, load())
    except Stop as e:
        print("NO SIGUE — " + str(e))
    except (OSError, ValueError, KeyError) as e:
        print("NO SIGUE — %s: %s" % (type(e).__name__, e))
    return 1


if __name__ == "__main__":
    sys.exit(main())
