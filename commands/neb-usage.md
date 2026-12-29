---
name: neb-usage
description: Gasto de tokens por REQ o por ventana de días, con subagentes; con `plugins`, audita los plugins activos (peso contra uso) y, con OK, apaga los que no se usan.
---

# /neb-usage — gasto de tokens y auditoría de plugins

El usuario invocó `/neb-usage` (opcionalmente con argumentos). Si el primer argumento es `plugins`, sigue § "Modo `plugins`"; si no, § "Modo `report`".

Resuelve el módulo (el clon de `NEB_HOME` si lo hay; si no, la raíz del plugin, que Claude Code sustituye al cargar este comando):

```bash
NEB_SRC="${NEB_HOME:-}"
case "$NEB_SRC" in ""|*/plugins/cache/*|*\\plugins\\cache\\*) NEB_SRC="${CLAUDE_PLUGIN_ROOT}" ;; esac
[ -f "$NEB_SRC/VERSION" ] || echo "Neb: no hay VERSION en '$NEB_SRC'. Si la ruta es la de NEB_HOME, corrígela; si quedó vacía, actualiza Claude Code (sustitución de CLAUDE_PLUGIN_ROOT en skills)" >&2
```

## Modo `report`

Argumentos (`$ARGUMENTS`), los de `hooks/lib/usage-tracker.py report`:

- sin argumentos — los últimos 14 días, con el gasto por REQ;
- `--days N` — otra ventana;
- `--req <slug>` — solo el REQ `<slug>` (nombre de su Change MD sin la fecha), con la lista de sus sesiones y la ruta de cada transcript;
- `--write <change MD>` — además escribe el bloque de uso entre `<!-- usage-tracker-start -->` y `<!-- usage-tracker-end -->` del Change MD (el slug sale de su nombre). Es el paso del Reporte de cierre ([`workflow/metrics.md`](../workflow/metrics.md) § "Tokens, costo y breakdown por modelo").

```bash
py "$NEB_SRC/hooks/lib/usage-tracker.py" report $ARGUMENTS   # o python / python3
```

Presenta la salida tal cual (ya es Markdown). Los USD son a precio de API, no el consumo del plan. Si el reporte dice que el total es parcial, nombra los modelos sin precio en `hooks/pricing.yml`.

## Modo `plugins`

Argumentos tras `plugins`: `--days N` (por defecto 90), `--settings <archivo>` (por defecto el `settings.json` del dir de config: `CLAUDE_CONFIG_DIR` o `~/.claude`) y `--projects <dir>` (los transcripts).

```bash
py "$NEB_SRC/hooks/lib/usage-tracker.py" plugins $REST   # $REST = los argumentos después de `plugins`; o python / python3
```

Es de solo lectura. Presenta la tabla, los candidatos y la lista de plugins en uso con skills que no se cargaron, tal cual. Esa lista es informativa: no lleva menú, porque `skillOverrides` no tiene efecto en skills de plugin (supuesto R24, desmentido) y desactivar quitaría también lo que sí se usa. Sin candidatos, termina ahí.

Con candidatos, ofrece un menú de selección por candidato (§ "Elecciones" de `general/communication.md`), en el orden del reporte. Cada menú lleva una línea de premisa con lo medido (peso, usos y último uso en la ventana); si los avisos de la salida dicen que un settings de proyecto del cwd declara ese plugin, la premisa lo dice también, porque ese valor gana y el cambio no rige en este proyecto. Las opciones, «Desactivarlo» primero y marcada «(Recomendado)»:

- **«Desactivarlo»** — *Claude pone `enabledPlugins.<id>` en `false`. Se va todo el plugin: sus skills, agentes y comandos y, si el reporte los nombra, sus MCP, hooks y LSP (p. ej. los hooks de seguridad `PreToolUse` de aws-core). Se revierte volviendo la clave a `true`.*
- **«Dejarlo»** — *no cambia nada.*

Las etiquetas son la respuesta del dev; la descripción nombra a Claude como quien escribe el settings. La razón de la recomendada va en su descripción, con el dato medido («cero usos en 90 días»).

Con la opción elegida (y solo con ella; «Dejarlo» no corre nada), con el mismo `--settings` que se le dio a `plugins`, si se dio:

```bash
py "$NEB_SRC/hooks/lib/usage-tracker.py" apply <id> disable [--settings <archivo>]     # o python / python3
```

`apply` es la única escritura: relee el settings justo antes, cambia solo esa clave y deja igual el contenido ajeno (reescribe el formato con la sangría detectada); rechaza `neb@*` y los plugins que no están en `true`. Tras aplicar, avisa en una línea que rige al abrir una sesión nueva (supuesto R25 de [`methodology/platform-assumptions.md`](../methodology/platform-assumptions.md)) y, si la salida lo trae, que un settings de proyecto del cwd declara ese plugin y su valor gana al de usuario.
