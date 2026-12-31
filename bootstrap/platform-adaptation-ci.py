#!/usr/bin/env python3
"""Adecuación a la plataforma: lo que corre alrededor de la sesión, en GitHub Actions y en la máquina del mantenedor.

Norma: profiles/self-applied/platform-adaptation.md § "Montaje". La sesión, que lee texto de un tercero y tiene terminal, vive
en una máquina que no puede publicar; otra, sin Claude, juzga lo que deja y lo sube. Uso, en el orden de
.github/workflows/platform-adaptation.yml:

  platform-adaptation-ci.py mount <estado>              (máquina de la sesión: deja el clon listo para `launch`)
  platform-adaptation-ci.py pack <main> <paquete>       (la misma, al terminar: junta lo publicado y el estado)
  platform-adaptation-ci.py retest <paquete>            (otros sistemas, sin credenciales: el piso del código, salvo la sesión real)
  platform-adaptation-ci.py deliver <paquete> <estado>  (la única que escribe: juzga, sube a `main` y guarda el estado)
  platform-adaptation-ci.py collect                     (máquina del mantenedor: trae los pendientes a su `neb.db`)

<estado> es una copia de la rama `adecuacion-estado`; <main>, una de `main` recién traída. Sale con 0 si cumplió y con 1 si
algo lo impide. Solo biblioteca estándar.
"""
import argparse
import contextlib
import datetime
import glob
import importlib.util
import json
import os
import re
import shutil
import sqlite3
import sys

_spec = importlib.util.spec_from_file_location("platform_adaptation", os.path.join(os.path.dirname(os.path.abspath(__file__)), "platform-adaptation.py"))
pa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pa)
import pendings  # noqa: E402 — de hooks/lib, que el programa ya puso en la ruta

ORIGIN, SEEDED = pa.PLACE + "/origin.git", pa.PLACE + "/sembrados.json"
DELIVERY = "refs/adecuacion/entrega"
BOT = ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com")
TASKS, RUNS, LAST, SEEN = "pendientes.json", "corridas.jsonl", "run.json", "visto"  # con codigo/*.patch, todo el estado
PATCH = re.compile(r"neb-[a-z0-9-]+\.\d+\.patch")
VIGIL = "neb-adecuacion-vigente"
SLUG = re.compile(r"\[(neb-plataforma-[a-z0-9-]+)\] ")  # los demás pendientes del dev no son de la adecuación


class Behind(pa.Stop):
    """`main` avanzó y tocó lo mismo: la corrida siguiente lo rehace, y no cuenta como intento."""


def load(path, missing):
    return json.loads(pa.read(path)) if os.path.exists(path) else missing


def dump(path, data):
    pa.write(path, json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def database():
    """La base de pendientes, abierta. Si no se puede (ocupada, ilegible, sin mudar), lo dice en lugar de reventar después."""
    try:
        con = pendings._db_for_cli()
    except pendings.DbUnavailable as e:
        raise pa.Stop("la base de pendientes no se pudo abrir: %s" % e)
    if con is None:
        raise pa.Stop("la base de pendientes no se pudo abrir")
    return con


def clean(data):
    if isinstance(data, dict):
        return {k: clean(v) for k, v in data.items()}
    return [clean(v) for v in data] if isinstance(data, list) else pa.scrub(data) if isinstance(data, str) else data


def public(name, text):
    """Un archivo del estado, limpio. En los de datos se limpia cada valor, para no partir su formato."""
    if name.endswith(".json"):
        return json.dumps(clean(json.loads(text)), ensure_ascii=False, indent=1) + "\n"
    if name.endswith(".jsonl"):
        return "".join(json.dumps(clean(json.loads(l)), ensure_ascii=False) + "\n" for l in text.splitlines())
    return pa.scrub(text)


class Clean:
    """La salida de este programa: las bitácoras de GitHub también son públicas, y el piso dice ahí qué ruta halló."""

    def __init__(self, out):
        self.out = out

    def write(self, text):
        return self.out.write(pa.scrub(text))

    def flush(self):
        self.out.flush()


def output(**values):
    """Las salidas del paso, que leen los demás trabajos."""
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8", newline="\n") as f:
            f.write("".join("%s=%s\n" % kv for kv in values.items()))


# ------------------------------------------------------------------------------------------------ la máquina de la sesión

def mount(a):
    """`origin` pasa a ser una copia local: la sesión trabaja y publica como en cualquier clon, y nada sale de aquí."""
    pa.git(pa.ROOT, "clone", "--quiet", "--bare", pa.ROOT, ORIGIN)
    for args in (("remote", "set-url", "origin", ORIGIN), ("fetch", "--quiet", "origin", "main"), ("config", "user.name", BOT[0]), ("config", "user.email", BOT[1])):
        pa.git(pa.ROOT, *args)
    hook = pa.ROOT + "/.git/hooks/pre-push"
    pa.write(hook, pa.read(pa.ROOT + "/hooks/pre-push-wrapper").replace("\r\n", "\n"))
    os.chmod(hook, 0o755)
    for name, place in ((SEEN, pa.SEEN), (RUNS, pa.PLACE + "/" + RUNS), (LAST, pa.RUN + "/run.json"), ("codigo", pa.SHELF)):
        if os.path.isdir(a.state + "/" + name):
            shutil.copytree(a.state + "/" + name, place)
        elif os.path.exists(a.state + "/" + name):
            pa.write(place, pa.read(a.state + "/" + name))
    items, seeded, con = load(a.state + "/" + TASKS, []), {}, database()

    def sow(con):
        for i, p in enumerate(items):
            if p["abierto"]:
                ref = pendings.create(con, "task", p["texto"], due_on=p["compromiso"])
                con.executemany("INSERT INTO pending_note (pending_id, note, ts) VALUES (?,?,?)", [(ref, n["nota"], n["fecha"]) for n in p["notas"]])
                seeded[ref] = i

    pendings._with_write_tx(con, sow)
    con.close()
    dump(SEEDED, {"inicio": now_text(), "pendientes": items, "ids": seeded})
    print("Montado sobre %s, con %d pendientes abiertos" % (pa.git(pa.ROOT, "log", "-1", "--format=%h %s").strip(), len(seeded)))
    return 0


def gather():
    """Los pendientes tras la corrida: los sembrados, con lo que cambió, y los nuevos, cada uno con su slug."""
    kept = load(SEEDED, {"pendientes": [], "ids": {}})
    items, con = kept["pendientes"], database()
    con.row_factory = sqlite3.Row
    for r in con.execute("SELECT * FROM pending WHERE type = 'task' ORDER BY id").fetchall():
        i = kept["ids"].get(str(r["id"]))
        if i is None:
            i, text = len(items), pa.tagged(dict(r))
            items.append({"texto": text if SLUG.match(text) else "[neb-plataforma-%s-%d] %s" % (datetime.date.today().isoformat(), r["id"], text)})
        items[i].update(abierto=r["status"] == "open", compromiso=r["due_on"], notas=[
            {"nota": n["note"], "fecha": n["ts"]} for n in con.execute("SELECT note, ts FROM pending_note WHERE pending_id = ? ORDER BY id", (r["id"],)).fetchall()])
    con.close()
    return clean(items)


def cut():
    """Una corrida que la sesión dejó a medias cuenta como intento, y la que no llegó a anotarse queda anotada."""
    if os.path.exists(pa.RUN + "/run.json"):
        state, why = pa.load(), "la sesión se cortó antes de terminar"
        if state["estado"] == pa.RUNNING:
            if state["clase"] == pa.CODE:
                pa.set_aside(state, why)
            pa.save(state, estado=pa.FAILED, motivo=why)
    path, began = pa.PLACE + "/" + RUNS, load(SEEDED, {}).get("inicio", "")
    lines = pa.read(path).splitlines() if os.path.exists(path) else []
    if not lines or json.loads(lines[-1])["inicio"] < began:
        pa.write(path, "\n".join(lines + [json.dumps({"inicio": began, "fin": now_text(), "falla": "la corrida se cortó antes de anotar cómo terminó"}, ensure_ascii=False)]) + "\n")


def replay(done, now):
    """`main` avanzó mientras la sesión trabajaba: rehace encima cada cambio publicado, con todo su piso, si no tocan lo mismo."""
    last = pa.load()
    os.remove(pa.SENT)
    for state in done:
        pa.remove_tree()
        pa.git(pa.ROOT, "worktree", "add", "--quiet", "-b", pa.BRANCH, pa.TREE, state["sha"])
        state = pa.save(dict(state, base=pa.git(pa.TREE, "rev-parse", "HEAD^").strip(), estado=pa.RUNNING))
        try:
            pa.ship(state, state["huella"])
        except (pa.Stop, OSError, ValueError) as e:
            pa.save(last)
            return str(e)
    if last["estado"] != pa.PUBLISHED:
        pa.save(last)
    return ""


def pack(a):
    cut()
    done, why = pa.sent(), ""
    if done:
        pa.git(ORIGIN, "fetch", "--quiet", a.main, "HEAD:refs/adecuacion/main")
        now = pa.git(ORIGIN, "rev-parse", "refs/adecuacion/main").strip()
        if pa.git(ORIGIN, "merge-base", now, "main").strip() != now:
            pa.git(ORIGIN, "update-ref", "refs/heads/main", now)
            why = replay(done, now)
        if len(pa.sent()):
            os.makedirs(a.package, exist_ok=True)
            pa.git(ORIGIN, "bundle", "create", "--quiet", a.package + "/entrega.bundle", "main", "^" + now)
    ready, items, folder = pa.sent(), gather(), a.package + "/estado"
    for name, place in ((SEEN, pa.SEEN), (RUNS, pa.PLACE + "/" + RUNS), (LAST, pa.RUN + "/run.json")):
        if os.path.exists(place):
            pa.write(folder + "/" + name, public(name, pa.read(place)))
    for p in glob.glob(pa.SHELF + "/*.patch"):
        pa.write(folder + "/codigo/" + os.path.basename(p), pa.scrub(pa.read(p)))
    dump(folder + "/" + TASKS, items)
    dump(a.package + "/entregas.json", clean({"listas": ready, "caidas": done[len(ready):], "motivo": why}))
    output(sha=pa.git(ORIGIN, "rev-parse", "main").strip() if ready else "", codigo="si" if any(s["clase"] == pa.CODE for s in ready) else "no")
    print("Paquete: %d commits por entregar, %d pendientes%s" % (len(ready), len(items), ". No se rehizo sobre el main de hoy: " + why if why else ""))
    return 1 if why else 0


# ------------------------------------------------------------------------------------------------ las máquinas que juzgan

def trailer(commit):
    """Qué dice ser el commit: su clase y sus versiones."""
    line = pa.git(pa.ROOT, "log", "-1", "--format=%(trailers:key=Sin-req,valueonly)", commit).strip()
    kind = next((k for k, start in ((pa.FACTS, pa.KEY), (pa.CODE, pa.CODE_KEY)) if line.startswith(start)), None)
    versions = re.findall(r"\d+\.\d+\.\d+", line)
    if not kind or not versions or line not in (pa.KEY + versions[0], pa.CODE_KEY + versions[0], pa.KEY + " a ".join(versions[:2])):
        raise pa.Stop("%s no trae el trailer de la adecuación: «%s»" % (commit[:7], line))
    return kind, versions


def judge(commit, how):
    """Abre el commit en su árbol y comprueba el piso contra su padre, con el programa de `main` y no con el del commit."""
    kind, versions = trailer(commit)
    base = pa.git(pa.ROOT, "rev-parse", commit + "^").strip()
    shutil.rmtree(pa.RUN, ignore_errors=True)
    os.makedirs(pa.RUN + "/lote")
    pa.remove_tree()
    pa.git(pa.ROOT, "worktree", "add", "--quiet", "-b", pa.BRANCH, pa.TREE, base)
    pa.script(pa.TREE, "check-references.py", "--save-baseline", pa.RUN + "/lote/referencias.json")
    before = pa.as_tuple(pa.read(pa.TREE + "/VERSION").strip())
    pa.git(pa.TREE, "reset", "--quiet", "--hard", commit)
    version = pa.read(pa.TREE + "/VERSION").strip()
    state = pa.save(dict(clase=kind, base=base, version=version, versiones=" a ".join(versions)))
    if version != "%d.%d.%d" % (before[0], before[1], before[2] + 1) or pa.with_version(pa.read(pa.TREE + "/" + pa.PLUGIN), version) != (pa.read(pa.TREE + "/" + pa.PLUGIN), 1):
        raise pa.Stop("%s no abre la versión que sigue: %s" % (commit[:7], version))
    how = pa.FULL if kind == pa.FACTS else how  # el lote solo cambia textos: sus verificadores son los de `main`
    bad = pa.verdict(state, how=how)
    if bad:
        raise pa.Stop("%s no cumple el piso (%s): %s" % (commit[:7], how, ", ".join(bad)))
    if pa.git(pa.TREE, "diff", "--quiet", commit, check=False)[0]:  # el piso ensambla el CHANGELOG: sin esto juzgaría el suyo y no el del commit
        raise pa.Stop("%s no trae el CHANGELOG que sale de ensamblarlo" % commit[:7])
    return kind, versions


def unpack(package):
    """Los commits que dejó la sesión, sin sacarlos todavía: uno o dos en línea sobre este `main`."""
    if not os.path.exists(package + "/entrega.bundle"):
        if os.environ.get("ADAPTATION_SHA"):
            raise pa.Stop("el paquete no trae los commits que anunció")
        return []
    pa.git(pa.ROOT, "fetch", "--quiet", package + "/entrega.bundle", "refs/heads/main:" + DELIVERY)
    tip, here = (pa.git(pa.ROOT, "rev-parse", r).strip() for r in (DELIVERY, "HEAD"))
    if tip != os.environ.get("ADAPTATION_SHA", ""):
        raise pa.Stop("el paquete trae %s y no el commit que se probó" % tip[:7])
    if pa.git(pa.ROOT, "merge-base", here, tip).strip() != here:
        raise Behind("main avanzó a %s mientras se probaba el cambio: la corrida siguiente lo rehace" % here[:7])
    commits = pa.git(pa.ROOT, "rev-list", "--reverse", here + ".." + tip).split()
    if not 1 <= len(commits) <= 2 or pa.git(pa.ROOT, "rev-list", "--merges", here + ".." + tip).strip():
        raise pa.Stop("se esperaban uno o dos commits en línea, y hay %d" % len(commits))
    kinds = [trailer(c)[0] for c in commits]
    if kinds not in ([pa.FACTS], [pa.CODE], [pa.FACTS, pa.CODE]):  # tras una corrección, juzgar otro commit correría lo que ella cambió
        raise pa.Stop("se esperaba el lote, una corrección o los dos en ese orden, y viene: " + ", ".join(kinds))
    return commits


def retest(a):
    for commit in unpack(a.package):
        kind, _ = judge(commit, pa.NO_SESSION)
        print("CUMPLE %s · %s" % (commit[:7], kind))
    return 0


def deliver(a):
    """Sube cada commit que cumple, en orden, y guarda el estado pase lo que pase: sin él, el intento no contaría."""
    done, why, spent, before = [], "", True, a.state
    after = a.package + "/estado" if os.path.exists(a.package + "/estado/" + TASKS) else ""
    try:
        if not after:
            raise pa.Stop("la máquina de la sesión no dejó su paquete")
        commits = unpack(a.package)
        if os.path.exists(before + "/" + SEEN):  # la marca es la más alta entre lo publicado y los lotes sin cambios
            pa.write(pa.SEEN, pa.read(before + "/" + SEEN))
        for commit in commits:
            kind, versions = judge(commit, pa.STATIC)
            if not pa.activated(kind):
                raise pa.Stop("la publicación sin OK de «%s» no está activada" % kind)
            if kind == pa.CODE and os.environ.get("ADAPTATION_RETEST") != "success":
                raise pa.Stop("la corrección no pasó la suite en los demás sistemas (%s)" % (os.environ.get("ADAPTATION_RETEST") or "no corrió"))
            if kind == pa.FACTS:
                follow = pa.choose(pa.parse_changelog(pa.download(pa.CHANGELOG_URL)), pa.analyzed("HEAD"), 10 ** 9)[0]
                if not set(versions) <= set(follow):
                    raise pa.Stop("las versiones del lote (%s) no son de las que siguen a la marca" % " a ".join(versions))
            rc, _, err = pa.git(pa.ROOT, "push", "origin", commit + ":refs/heads/main", check=False)
            if rc:
                raise (Behind if re.search(r"fetch first|non-fast-forward", err) else pa.Stop)("el push no pasó: " + err.strip()[-600:])
            done.append(commit)
            print("PUBLICADO %s · %s" % (commit[:7], pa.git(pa.ROOT, "log", "-1", "--format=%s", commit).strip()))
    except Exception as e:
        why, spent = "%s%s" % ("" if isinstance(e, pa.Stop) else type(e).__name__ + ": ", e), not isinstance(e, Behind)
        print("NO SIGUE — " + why)
    lines, entry = pa.read(before + "/" + RUNS).splitlines() if os.path.exists(before + "/" + RUNS) else [], {"inicio": now_text(), "fin": now_text()}
    if after:
        try:
            late = settle(a.package, done, why, spent, before, after)
            if os.path.exists(after + "/" + RUNS):
                lines = pa.read(before + "/" + RUNS).splitlines()
                entry = json.loads(lines.pop())
        except Exception as e:  # un paquete mal formado: la corrida se anota igual
            late = "el estado que dejó la sesión no se pudo guardar: %s: %s" % (type(e).__name__, e)
            print("NO SIGUE — " + late)
        why = "; ".join(filter(None, (why, late)))
    entry["publicado"] = [c[:7] for c in done]
    if why:
        entry["falla"] = "; ".join(filter(None, (entry.get("falla"), pa.scrub(why))))
    pa.write(before + "/" + RUNS, "\n".join(lines + [json.dumps(entry, ensure_ascii=False)]) + "\n")
    pa.git(before, "add", "--all", "--", ".")
    pa.git(before, "-c", "user.name=" + BOT[0], "-c", "user.email=" + BOT[1], "commit", "--quiet", "-m", "estado: corrida del " + entry["inicio"])
    pa.git(before, "push", "--quiet", "origin", "HEAD:refs/heads/" + pa.KEPT)
    return 1 if why else 0


def now_text():
    return datetime.datetime.now().isoformat(timespec="seconds")


def undo(state, why, spent, items, before, after):
    """Lo que la sesión dio por publicado no llegó a `main`. Si cuenta como intento, queda como lo dejaría `publish`."""
    if state["clase"] == pa.FACTS:
        if spent:
            dump(after + "/" + LAST, dict(state, estado=pa.FAILED, motivo=pa.scrub(why)[:600]))
        return
    task = next((p for p in items if p["texto"].startswith("[%s]" % state["slug"])), None)
    if not task:
        return
    for p in glob.glob("%s/codigo/%s.*.patch" % (before, state["slug"])):  # al darla por publicada, la sesión los borró
        pa.write(after + "/codigo/" + os.path.basename(p), pa.read(p))
    task["abierto"] = True
    if spent:
        pa.write("%s/codigo/%s.%s.patch" % (after, state["slug"], state["intento"]), pa.scrub(pa.git(pa.ROOT, "diff", state["sha"] + "^", state["sha"], "--", ".", *[":(exclude)" + p for p in pa.GOVERNANCE], check=False)[1]))
        if state["intento"] >= pa.MAX_TRIES:
            task["compromiso"] = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    task["notas"].append({"nota": pa.scrub(pa.failed_note(state["slug"], state["intento"], why) if spent else "No se publicó, y no cuenta como intento: " + why), "fecha": now_text()})


def settle(package, done, why, spent, before, after):
    """Deshace en el estado lo que no llegó a `main` y lo guarda. Devuelve el motivo, si `main` avanzó mientras la sesión trabajaba."""
    parcel, items = load(package + "/entregas.json", {"listas": [], "caidas": [], "motivo": ""}), load(after + "/" + TASKS, [])
    [(p["texto"] + "", p["abierto"], p["compromiso"], [n["nota"] + n["fecha"] for n in p["notas"]]) for p in items]  # si no traen su forma, no se guardan
    if os.path.exists(after + "/" + RUNS):
        last = json.loads(pa.read(after + "/" + RUNS).splitlines()[-1])
        last["inicio"] + last["fin"] + last.get("falla", "")
    late = "main avanzó y no se pudo rehacer encima: " + parcel["motivo"] if parcel["motivo"] else ""
    for n, state in enumerate(parcel["listas"][len(done):]):
        undo(state, why if n == 0 else "esperaba al lote de hechos, que no se publicó", spent and n == 0, items, before, after)
    for state in parcel["caidas"]:
        undo(state, late, False, items, before, after)
    dump(after + "/" + TASKS, items)
    keep(after, before)
    return late


def keep(after, before):
    """Pasa el estado del paquete a la copia de su rama: solo los archivos que le tocan, y todos o ninguno."""
    ready = {name: public(name, pa.read(after + "/" + name)) for name in (SEEN, LAST, RUNS, TASKS) if os.path.exists(after + "/" + name)}
    for name, text in ready.items():
        pa.write(before + "/" + name, text)
    shutil.rmtree(before + "/codigo", ignore_errors=True)
    for p in sorted(glob.glob(after + "/codigo/*"))[:50]:
        if PATCH.fullmatch(os.path.basename(p)):
            pa.write(before + "/codigo/" + os.path.basename(p), pa.scrub(pa.read(p)))


# ------------------------------------------------------------------------------------------------ la máquina del mantenedor

def collect(_):
    """Trae los pendientes de la rama de estado, que es pública: son datos, y solo entran los que llevan un slug de Neb. El
    vigía sale vencido si la última corrida falló y, si ninguna corre, a los 8 días."""
    pa.git(pa.ROOT, "fetch", "--quiet", "origin", pa.KEPT)
    items = json.loads(pa.git(pa.ROOT, "show", "FETCH_HEAD:" + TASKS))
    last = json.loads(pa.git(pa.ROOT, "show", "FETCH_HEAD:" + RUNS).splitlines()[-1])
    con = database()
    try:
        pendings._with_write_tx(con, lambda con: merge(con, items, last))
    finally:
        con.close()
    print("Recogido: corrida del %s, %d pendientes abiertos" % (last["inicio"], sum(p["abierto"] for p in items)))
    return 0


def merge(con, items, last):
    def find(slug):
        return con.execute("SELECT id, status FROM pending WHERE slug = ? OR substr(context_origin, 1, ?) = ? ORDER BY id DESC", (slug, len(slug) + 2, "[%s]" % slug)).fetchone()

    def missing(ref, notes):
        have = {n for (n,) in con.execute("SELECT note FROM pending_note WHERE pending_id = ?", (ref,))}
        fresh = [n for n in notes if n not in have]
        for n in fresh:
            pendings.add_note(con, ref, n)
        return fresh

    for p in items:
        slug, notes = SLUG.match(p["texto"]), [n["nota"][:8000] for n in p["notas"]]
        row = slug and find(slug.group(1))
        closed = bool(row) and row[1] != "open"
        if not slug or not p["abierto"] and (closed or not row) or closed and pa.TASK.match(p["texto"]):  # el código que el dev cerró no se reabre
            continue
        ref = row[0] if row else pendings.create(con, "task", p["texto"][:8000], due_on=p["compromiso"])
        fresh = missing(ref, notes)
        if not p["abierto"]:
            pendings.archive(con, ref, "resolved-otherwise", "Cerrado por la adecuación a la plataforma")
        elif fresh:  # la corrida agregó algo que el dev no ha visto; si no, lo que él puso se queda
            pendings.revive(con, ref, "Reabierto: una versión nueva de Claude Code le agregó algo")
            con.execute("UPDATE pending SET due_on = ? WHERE id = ?", (p["compromiso"], ref))
    row = find(VIGIL)
    ref = row[0] if row else pendings.create(con, "task", "[%s] Vigila que la adecuación de Neb a la plataforma corra" % VIGIL)
    pendings.revive(con, ref, "Reabierto: la adecuación a la plataforma volvió a correr")  # se archiva al apagarla
    today, fell = datetime.date.today(), last.get("falla")
    if fell:
        missing(ref, ["La corrida del %s falló: %s" % (last["inicio"], fell[:4000])])
    due = today - datetime.timedelta(days=1) if fell else datetime.date.fromisoformat(last["fin"][:10]) + datetime.timedelta(days=8)
    con.execute("UPDATE pending SET due_on = ? WHERE id = ?", (due.isoformat(), ref))


def main(argv=None):
    if sys.stdout is None:  # la tarea programada de `collect` corre sin consola
        sys.stdout = sys.stderr = open(os.devnull, "w", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, args in (("mount", ("state",)), ("pack", ("main", "package")), ("retest", ("package",)), ("deliver", ("package", "state")), ("collect", ())):
        c = sub.add_parser(name)
        for arg in args:
            c.add_argument(arg, type=lambda p: os.path.abspath(p).replace("\\", "/"))
    a = p.parse_args(argv)
    with contextlib.redirect_stdout(Clean(sys.stdout)):
        return do(a)


def do(a):
    try:
        return {"mount": mount, "pack": pack, "retest": retest, "deliver": deliver, "collect": collect}[a.cmd](a)
    except pa.Stop as e:
        print("NO SIGUE — " + str(e))
    except (OSError, ValueError, KeyError, sqlite3.Error) as e:
        print("NO SIGUE — %s: %s" % (type(e).__name__, e))
    return 1


if __name__ == "__main__":
    sys.exit(main())
