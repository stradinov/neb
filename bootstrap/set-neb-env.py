#!/usr/bin/env python3
"""set-neb-env.py — Setea variables de entorno de Neb en ~/.claude/settings.json (campo `env`).

Merge NO destructivo: preserva el resto del settings. Un settings existente se reescribe con `update_json`
(hooks/lib/usage-tracker.py): escritura a un temporal verificada, en el destino real de un settings enlazado
(dotfiles), conservando el BOM, el fin de línea y la sangría. Uno ausente se crea en su `realpath`.
Cross-platform (Python; evita el problema de archivos de texto en Windows). Usado por
setup-workspace.sh / wakeup para conectar el workspace (NEB_WORKSPACE) sin que el usuario
edite settings.json a mano.

Uso:
    python set-neb-env.py NEB_WORKSPACE=/ruta [NEB_HOME=/ruta ...] [--settings <path>]

Defensivo: settings.json ilegible -> aborta sin tocar (exit 1). Sin cambios -> no reescribe.
"""
import json
import os
import sys
import tempfile

_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "lib")
sys.path.insert(0, _LIB)


SIN_CAMBIOS = object()


def _pending(env, pairs):
    return [('env', key, val) for key, val in pairs.items() if env.get(key) != val]


def _rewrite(settings, pairs):
    """Escribe los cambios en un settings existente por update_json; devuelve None, el motivo de error, o
    SIN_CAMBIOS si otro proceso ya dejó esos valores al releerlo (entonces no escribe)."""
    try:
        import autoupdate                  # solo importa la biblioteca estándar
        update_json = autoupdate._update_json()
    except (OSError, ImportError, AttributeError) as exc:
        return "no se pudo cargar update_json (%s)" % exc
    raced = []

    def mutate(data):
        env = data.setdefault('env', {})
        if not isinstance(env, dict):
            raise ValueError("settings.json: 'env' no es un objeto")
        changes = _pending(env, pairs)
        if not changes:
            raced.append(True)
            raise ValueError("sin cambios")
        env.update({key: val for _env, key, val in changes})
        return changes

    try:
        changes, error = update_json(settings, mutate)
    except (OSError, ValueError) as exc:   # mkstemp y la relectura quedan fuera de sus try
        return "no se escribió %s: %s" % (settings, exc)
    if changes:
        return None
    if raced:
        return SIN_CAMBIOS
    return error or "no se aplicó el cambio"


def main():
    args = sys.argv[1:]
    settings = os.path.join(os.path.expanduser('~'), '.claude', 'settings.json')
    pairs = {}
    i = 0
    while i < len(args):
        a = args[i]
        if a == '--settings':
            settings = args[i + 1]
            i += 2
            continue
        if '=' in a:
            k, _, v = a.partition('=')
            pairs[k] = v
        i += 1

    if not pairs:
        sys.stderr.write("Uso: set-neb-env.py KEY=VALUE ... [--settings <path>]\n")
        sys.exit(1)

    data = {}
    existed = os.path.isfile(settings)
    if existed:
        try:
            with open(settings, encoding='utf-8-sig') as fh:
                data = json.load(fh)
        except (OSError, ValueError) as exc:
            sys.stderr.write("settings.json ilegible (%s); abortando sin tocar.\n" % exc)
            sys.exit(1)
        if not isinstance(data, dict):
            sys.stderr.write("settings.json no es un objeto JSON; abortando.\n")
            sys.exit(1)

    env = data.setdefault('env', {})
    if not isinstance(env, dict):
        sys.stderr.write("settings.json: 'env' no es un objeto; abortando.\n")
        sys.exit(1)

    error = _rewrite(settings, pairs) if existed and _pending(env, pairs) else None
    if not _pending(env, pairs) or error is SIN_CAMBIOS:
        sys.stdout.write("settings.json: valores ya correctos, sin cambios.\n")
        return

    if existed:
        if error:
            sys.stderr.write("No se pudo escribir settings.json (%s).\n" % error)
            sys.exit(1)
        sys.stdout.write("settings.json actualizado: %s\n" % ', '.join('%s=%s' % kv for kv in pairs.items()))
        return

    env.update(pairs)
    settings = os.path.realpath(settings)  # un enlace a un settings que aún no existe se crea en su destino
    os.makedirs(os.path.dirname(settings) or '.', exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(settings) or '.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write('\n')
        os.replace(tmp, settings)
    except OSError as exc:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        sys.stderr.write("No se pudo escribir settings.json (%s).\n" % exc)
        sys.exit(1)
    sys.stdout.write("settings.json actualizado: %s\n" % ', '.join('%s=%s' % kv for kv in pairs.items()))


if __name__ == '__main__':
    main()
