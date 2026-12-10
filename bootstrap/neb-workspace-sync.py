#!/usr/bin/env python3
"""
neb-workspace-sync.py — mantiene al día el clon del espacio de trabajo (`NEB_WORKSPACE`) al iniciar sesión
(Neb, desde 8.18.0).

  al-iniciar          la entrada de SessionStart (hooks/hooks.json, matchers startup y clear). No toca la red:
                      emite la presentación y los avisos pendientes para el contexto de Claude y lanza el worker
                      desacoplado. Una vez cargado el guion, sale siempre con 0: con otro código, el envoltorio
                      `python … || python3 … || py -3 …` la volvería a correr.
  worker [--grace S]  el proceso desacoplado: espera S segundos (por omisión 5), toma el candado y hace
                      `git fetch` de la rama actual y `git merge --ff-only`. No emite nada; sale siempre con 0.

Se apaga con `workspace.sync.enabled: false` en config.json. Documento: tooling/workspace-sync.md.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "hooks", "lib"))


def _load_bootstrap():
    """El módulo del arranque de este mismo árbol: _project_opts_out, is_internal_subsession y _emit."""
    import importlib.util
    path = os.path.join(ROOT, "bootstrap", "neb-bootstrap-context.py")
    spec = importlib.util.spec_from_file_location("neb_bootstrap_context_own", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def al_iniciar():
    try:
        import workspace_sync
        bc = _load_bootstrap()
        text = workspace_sync.al_iniciar(skip=bc.is_internal_subsession() or bc._project_opts_out())
        if text:
            bc._emit(text)
    except Exception as e:  # noqa: BLE001 — nunca sale con otro código ni emite un traceback
        try:
            sys.stderr.write("[neb-workspace-sync] al-iniciar: %s\n" % type(e).__name__)
        except Exception:  # noqa: BLE001
            pass
    return 0


def worker(argv):
    try:
        import workspace_sync
        grace = workspace_sync.GRACE
        if len(argv) >= 2 and argv[0] == "--grace":
            grace = max(0.0, float(argv[1]))
        workspace_sync.run_worker(grace=grace)
    except Exception:  # noqa: BLE001 — proceso desacoplado: nadie lee su salida
        pass
    return 0


def main(argv):
    if argv[:1] == ["al-iniciar"]:
        return al_iniciar()
    if argv[:1] == ["worker"]:
        return worker(argv[1:])
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
