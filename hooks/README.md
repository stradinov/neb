# Hooks

Hooks de Neb. El plugin registra en `hooks/hooks.json` el `SessionStart` y los hooks opcionales de esta página; los opcionales corren solo si se activan con `NEB_HOOKS` o `NEB_PROJECT_HOOKS` (ver § "Bajo el plugin de Neb").

## Hooks disponibles

### save-approved-plan

`PostToolUse` con matcher `ExitPlanMode`. Solo guarda planes **aprobados** (`PostToolUse` solo dispara al éxito; `ExitPlanMode` solo "tiene éxito" cuando el usuario aprueba). Cubre la vía **plan mode**; los planes aprobados conversacionalmente (media/alta) se persisten vía `Write` — ver [`workflow/approved-plans.md`](../workflow/approved-plans.md) § "Persistencia conversacional".

- **Output**: `<datos>/approved-plans/<YYYYMMDD-HHMMSS>-<proyecto>-<slug>.md`, en la carpeta de datos de Neb (convencionalmente `~/.neb`; ver [`tooling/config.md`](../tooling/config.md)).
- **Carpeta**: única global, fuera de cualquier repo, no versionada. Es solo el lugar de caída: al crear el Change MD, Claude mueve el plan a `changes/plans/` del repo (ver [`workflow/approved-plans.md`](../workflow/approved-plans.md) § "Vías de persistencia").
- **Bajo el plugin**: lo corre `hooks/lib/approved_plan.py` (Python, sin `jq`). El slug es ASCII completo (`ñ` → `n`, símbolos → `-`).
- **Entrada de settings con clon** (`save-approved-plan.sh`): requiere `bash`, `jq`, `iconv` y `NEB_HOME` apuntando al clon. En Git Bash, `iconv //TRANSLIT` trunca el slug en el primer carácter no ASCII.

### PreCompact legacy (retirados en 6.30.0)

La plantilla de settings del dev traía dos hooks `PreCompact`: un agente (`matcher: "auto"`) que copiaba el estado del REQ activo al draft del Change MD antes de compactar, y una guardia (`matcher: "manual"`) que frenaba `/compact` si el draft tenía más de 15 minutos sin cambios. Se retiraron: el estado del REQ sobrevive a la compactación porque vive en su `active_*.md`, `logbook-sync` lo captura en `PreCompact`, el arranque se reinyecta y [`general/compaction.md`](../general/compaction.md) le dice al resumen qué conservar. El draft lo actualiza Claude en cada fase mayor ([`workflow/changes.md`](../workflow/changes.md) § "Ciclo de vida del draft").

Si tu `~/.claude/settings.json` todavía los tiene, quítalos; el `PreCompact` de `logbook-sync` se queda.

### Medidor de uso (`/neb-usage`) — antes hook `usage-tracker`

No es un hook: es el CLI `hooks/lib/usage-tracker.py` (`report`, `plugins` y `apply`) y el comando [`/neb-usage`](../commands/neb-usage.md). Lee los transcripts de `~/.claude/projects` y reporta tokens y USD a precio de API, por REQ o por ventana de días. El bloque de uso del Change MD se escribe al cerrar el REQ con `/neb-usage --write <change MD>` ([`workflow/metrics.md`](../workflow/metrics.md) § "Tokens, costo y breakdown por modelo").

- **Qué cuenta**: el hilo principal y los subagentes, incluidos los agentes de workflow, cada uno con su `agentType`. Cuenta una llamada por `message.id` y deduplica entre archivos (copias de `--resume` y forks); separa la escritura de caché de 5 min y de 1 h. El formato del transcript del que depende es el supuesto R21 de [`methodology/platform-assumptions.md`](../methodology/platform-assumptions.md).
- **Atribución**: una llamada del hilo principal va al último REQ cuyo Change MD o `active_*.md` editó la sesión hasta ese momento (`Write`/`Edit`); un `active_*.md` cuenta para el Change MD de su campo `Draft changes MD` (o `Change MD`; si no, la primera ruta `changes/AAAA-MM-DD-<slug>.md` que cite) o, si no cita ninguno, para el slug de su nombre de archivo. Las llamadas previas al primer toque van al primer REQ tocado; una sesión sin toques queda «sin REQ». Una llamada de subagente va al REQ vigente en el hilo principal a su misma hora. Las ediciones hechas por Bash o desde un subagente no atribuyen.
- **Señales**: % de llamadas del hilo principal con más de 300k de contexto (y la mediana), compactaciones por disparo y relecturas del transcript completo tras compactar.
- **Precios**: `hooks/pricing.yml`, tabla manual; actualizarla cuando Anthropic publique un modelo o cambie un precio. Un modelo sin precio deja el total marcado como parcial.
- **Escritura**: `--write` solo reemplaza lo que hay entre `<!-- usage-tracker-start -->` y `<!-- usage-tracker-end -->`; sin marcadores no escribe. No guarda estado propio.
- **Auditoría de plugins (`plugins`, 6.31.0)**: `/neb-usage plugins` corre `usage-tracker.py plugins [--days N] [--settings <archivo>] [--projects <dir>]` (por defecto 90 días y el `settings.json` y `projects/` del dir de config: `CLAUDE_CONFIG_DIR` o `~/.claude`). Solo lectura.
  - **Qué lee**: los plugins con `enabledPlugins` en `true` del settings de usuario (`neb@*` se lee, pero no sale en el reporte ni se aplica), su `installPath` de `plugins/installed_plugins.json` y su entrada del marketplace (`plugins/known_marketplaces.json`); ubicación y formato de esos archivos: supuesto R26.
  - **Peso fijo**: caracteres de la `description` de `skills/*/SKILL.md`, `agents/*.md` y `commands/*.md`. Componentes que también se pierden al desactivar: MCP, hooks y LSP, de los archivos del plugin, de su `plugin.json` y de su entrada del marketplace (un plugin `strict: false` puede no traer `plugin.json`).
  - **Uso en la ventana**: `mcp__plugin_<nombre>_*`, `Agent`/`Task` con `subagent_type` `<nombre>:*`, `Skill` con `skill` `<nombre>:*` y `<command-name>/<nombre>:…</command-name>` en las líneas `user` (también sin calificar, si el nombre coincide con un solo comando o skill de los plugins activos). Un comando que es un skill cuenta como carga de skill. Un `Skill` que apunta a un comando del plugin cuenta como comando. Cada uso cuenta una vez aunque el bloque se repita en copias del transcript (`[asumido]` las copias de `--resume` y los forks conservan `tool_use.id` y `uuid`). Formas del transcript: supuesto R21.
  - **Veredicto**: con skills, agentes, comandos o MCP y cero usos, «desactivar»; con usos, «en uso»; si además tiene skills y ninguno se cargó, el reporte lo lista aparte, de mayor a menor peso de skills y sin acción (`skillOverrides` no tiene efecto en skills de plugin: supuesto R24, desmentido; name-only se retiró en 6.31.1); sin nada de eso (solo LSP o hooks), «no auditable», nunca candidato. Avisa si el `.claude/settings.json` o `settings.local.json` del cwd declara el plugin, porque ese valor gana.
  - **Qué no lee**: rutas propias de skills, agentes o comandos declaradas en `plugin.json` (lo avisa), skills sueltos ni MCP del usuario, ni plugins activados solo en un settings de proyecto, local o administrado. El peso no descuenta el recorte que Claude Code aplica al listado de skills (`[asumido]`).
- **Aplicar (`apply`, 6.31.0)**: `usage-tracker.py apply <id> disable [--settings <archivo>]` es la única escritura del medidor y solo se corre con OK del dev desde el menú de `/neb-usage plugins`. Pone `enabledPlugins.<id>` en `false`. Rechaza `neb@*` y los plugins que no están en `true`. Relee el archivo justo antes (si es un enlace, escribe en su destino), escribe a un temporal del mismo directorio con el modo del original, verifica que parsea, que trae el cambio y que ninguna otra clave cambió, y reemplaza; el contenido ajeno queda igual, pero el formato se reescribe con la sangría detectada. Si algo falla, el archivo queda intacto y sin temporal a su lado, también cuando es de solo lectura (exit 1). Rige en la sesión siguiente (supuesto R25). La misma escritura (`update_json`) la usan el catálogo de la migración guiada (`hooks/lib/_machine.py`), el paso libre de `migrations/8.5.0.py`, `hooks/lib/autoupdate.py` y `bootstrap/set-neb-env.py`: un cambio con valor `DELETE` declara una subclave quitada, y la verificación comprueba que ya no esté. Con la subclave en `None` (8.5.0), `DELETE` declara quitada la clave raíz: la verificación exige que la clave ya no exista (no basta con `null`), y rechaza quitar una clave que no estaba, quitarla y cambiarla a la vez, o una subclave `None` con otro valor.
- **Retiro del hook (6.29.0)**: el hook `Stop` `usage-tracker` leía `model` y `usage` fuera de `message`, donde el transcript no los trae (registraba ceros), no deduplicaba y atribuía al `active_*.md` de mtime mayor. El nombre ya no corre desde `NEB_HOOKS` / `NEB_PROJECT_HOOKS`, y el arranque avisa que se retiró si sigue ahí (`RETIRED` en `hooks/neb-hook.py`).

**Lógica completa**: `hooks/lib/usage-tracker.py`.

### logbook-sync

`Stop` + `SessionEnd` + `PreCompact` — registra o actualiza la entrada del REQ activo (o de la sesión exploratoria) en la **bitácora de relevo**, la base local `<datos>/neb.db`. De la conversación solo guarda el resumen del exploratorio (los primeros 120 caracteres del primer mensaje); el resto no se guarda. Lineamiento en [`tooling/logbook.md`](../tooling/logbook.md); artefacto en [`workflow/logbook.md`](../workflow/logbook.md).

- **Tipo**: `command`. Bajo el plugin, `hooks/neb-hook.py` llama directo a `hooks/lib/logbook.py`. Para una entrada de settings con clon hay dos wrappers hermanos: `logbook-sync.sh` (Linux/Mac, requiere `jq`) y `logbook-sync.ps1` (Windows).
- **Requiere**: Python 3 (`py` / `python` / `python3`) con `sqlite3` (stdlib) 3.35.5 o superior. Los wrappers requieren además `NEB_HOME`, que ubica el módulo; el esquema sale siempre del árbol del módulo, no del 5.º argumento ([`tooling/migrations.md`](../tooling/migrations.md) § "Esquema con el módulo").
- **`SessionEnd` al salir**: Claude Code da 1.5 s a los hooks de `SessionEnd`, y el `timeout` de un hook de plugin no amplía ese presupuesto. La captura de `Stop` y `PreCompact` ya cubre el último turno.
- **REQ vinculado**: en `Stop` y `PreCompact`, después del commit de la captura, liga la sesión a los REQ vinculados cuyo Change MD escribió, o sobre los que corrió `vincular` (`link <ruta>`), y registra los nuevos ([`workflow/logbook.md`](../workflow/logbook.md) § "REQ vinculado"). Tiene un límite de 4 s, nunca corre `git log` y no corre en `SessionEnd`. Nunca bloquea la captura: corre cuando la captura ya está confirmada, y un fallo suyo se descarta.
- **Input**: JSON por stdin (`session_id`, `cwd`, `transcript_path`, `hook_event_name`). Si falta cualquiera de los cuatro o viene vacío, la entrada sale con `exit 0` sin capturar ni escribir en stdout.
- **Windows, entrada de settings con clon**: declarar `"shell": "powershell"` con `logbook-sync.ps1` (ver § "Filosofía").
- **Defensivo**: ante cualquier falla (DB inaccesible, sin REQ activo) `exit 0`. Sin Python, la entrada del plugin sale con 1, un error que no bloquea (§ "Filosofía"; supuesto R37), y los wrappers de settings con 0; ninguno bloquea el turno ni la compactación. Con la base sin mudar (todavía en `~/.claude`) no captura hasta mudarla; el inicio de sesión corre la migración guiada que la muda ([`tooling/logbook.md`](../tooling/logbook.md) § "Base sin mudar").
- **Base que no se puede operar, o paso de base detenido**: el wrapper también descarta ese `stderr`. La captura no escribe, salvo si el paso detenido y todos los posteriores tienen `espera`: entonces la base sigue operando en su versión. Un respaldo fallido o un error al aplicar el paso dejan su motivo en la base (`schema_step_error`); el de un `precheck` se recalcula. Los muestran el aviso de migración del inicio de sesión y `bootstrap/neb-migrate.py status` ([`tooling/migrations.md`](../tooling/migrations.md)).
- **Activación voluntaria**: `logbook-sync` en `NEB_HOOKS` (personal) o en `NEB_PROJECT_HOOKS` (proyecto); ver § "Bajo el plugin de Neb".
- **Subsesión interna del corrector**: si `NEB_INTERNAL_SUBSESSION=1` (alias legacy `CLAUDE_PREPROCESS_RECURSION`), `exit 0` — no escribe la subsesión Haiku a la bitácora. Ver `hooks/lib/subsession.py`.
- **Lógica completa**: `hooks/lib/logbook.py` (modo hook de captura + CLI del comando `/logbook`); el REQ vinculado (vínculo en la captura y los verbos `link`, `trace` y `unlink`) en `hooks/lib/req_link.py`.

### notify-on-permission.{ps1,sh}

`Notification` — reproduce un WAV cuando Claude pide permiso para una herramienta o el prompt input lleva idle > 60s. **Activación voluntaria y personal** (`NEB_HOOKS`): lineamiento completo en [`tooling/notify-on-permission.md`](../tooling/notify-on-permission.md).

- **Tipo**: `command`. Dos scripts hermanos: `.ps1` (Windows) + `.sh` (Linux/Mac). Bajo el plugin, `hooks/neb-hook.py` elige el del sistema operativo.
- **Requiere**:
  - **Windows**: PowerShell 5+. El dispatcher lo llama con `-ExecutionPolicy Bypass`; una entrada de settings con clon requiere `NEB_HOME`.
  - **Linux/Mac**: `bash`, un player en PATH (`afplay`/`paplay`/`aplay`/`play`). `jq` es blando (sin él, defaults completos).
- **Input**: JSON por stdin (no se usa — sin walk-back).
- **Output**: ninguno (reproduce audio async en background process).
- **Defensivo**: ante cualquier falla (config malformado, WAV ausente, player ausente), `exit 0` silencioso. Si el hook está activado y no suena como se configuró, el arranque de la sesión lo avisa.
- **Configurable** en la sección `notify.permission` de `<datos>/config.json` ([`tooling/config.md`](../tooling/config.md)): `enabled`, `wav`. Por defecto: 1 chime fijo. Sin scaling ni `min_seconds` (el evento no tiene duración medible).
- **Sonido**: el mismo resolvedor y los mismos valores de `wav` que `notify-on-stop` (siguiente sección).
- **Guard de subsesión interna**: chequea `NEB_INTERNAL_SUBSESSION=1` (alias legacy `CLAUDE_PREPROCESS_RECURSION`), igual que `notify-on-stop`.
- **Coexiste con `Stop`** (`notify-on-stop`): eventos semánticamente distintos; pueden disparar chimes en secuencia. Ver `tooling/notify-on-permission.md` § "Coexistencia con `notify-on-stop`".

### notify-on-stop.{ps1,sh}

`Stop` — reproduce un WAV cada vez que Claude termina un turno. **Activación voluntaria y personal** (`NEB_HOOKS`): lineamiento completo en [`tooling/notify-on-stop.md`](../tooling/notify-on-stop.md).

- **Tipo**: `command`. Dos scripts hermanos: `.ps1` (Windows) + `.sh` (Linux/Mac). Bajo el plugin, `hooks/neb-hook.py` elige el del sistema operativo.
- **Requiere**:
  - **Windows**: PowerShell 5+. El dispatcher lo llama con `-ExecutionPolicy Bypass`; una entrada de settings con clon requiere `NEB_HOME`.
  - **Linux/Mac**: `bash`, `jq` (requisito blando — sin jq, defaults + 1 chime de cortesía), un player en PATH (`afplay`/`paplay`/`aplay`/`play`).
- **Input**: JSON por stdin con `transcript_path`.
- **Output**: ninguno (reproduce audio async en background process).
- **Defensivo**: ante cualquier falla (config malformado, WAV ausente, transcript ilegible, player ausente), `exit 0` silencioso. Si el hook está activado y no suena como se configuró, el arranque de la sesión lo avisa.
- **Configurable** en la sección `notify.stop` de `<datos>/config.json` ([`tooling/config.md`](../tooling/config.md)): `enabled`, `wav`, `min_seconds`, `max_chimes`, `scaling` (`per-minute` o `fixed`). Por defecto: 1 chime + 1 por cada minuto del turno (max 5), skip si < 10s.
- **Sonido**: `wav` nulo suena `sounds/neb-chime.wav`, que viene con el plugin (CC0, ficha en [`sounds/README.md`](sounds/README.md)). En Windows, `"chimes"` usa el `chimes.wav` del sistema y `"chimes-loud"` una versión amplificada que se genera en local; una ruta absoluta usa ese archivo. Lo resuelve `lib/notify_sound.py`: el dispatcher pasa la config efectiva en `NEB_NOTIFY_ENABLED`, `NEB_NOTIFY_WAV` (la ruta ya resuelta), `NEB_NOTIFY_MIN_SECONDS`, `NEB_NOTIFY_MAX_CHIMES` y `NEB_NOTIFY_SCALING` (a `notify-on-permission`, solo las dos primeras), y el script invocado directo se la pide a su CLI (`notify_sound.py config <hook>`). Valores y respaldos: [`tooling/notify-on-stop.md`](../tooling/notify-on-stop.md) § "Configuración personal default".
- **Guard de subsesión interna**: chequea `NEB_INTERNAL_SUBSESSION=1` (alias legacy `CLAUDE_PREPROCESS_RECURSION`) y abandona — evita el "chime fantasma" del subproceso `claude -p` invocado por [`preprocess-prompt.py`](#preprocess-promptpy). Cross-link en `tooling/notify-on-stop.md` § "Guard de subsesión interna".

### preprocess-prompt.py

`UserPromptSubmit` — corrige ortografía/sintaxis del prompt del dev y prepara eco + confirmación antes de que Claude actúe. **Activación voluntaria y personal** (`NEB_HOOKS`): lineamiento completo en [`tooling/prompt-preprocessing.md`](../tooling/prompt-preprocessing.md).

- **Tipo**: `command` (script Python cross-OS Linux/Mac/Windows).
- **Requiere**: Python 3 en PATH (`py` / `python` / `python3`), `claude` CLI en PATH.
- **Input**: JSON por stdin con `prompt`, `session_id`, `cwd`, `permission_mode`.
- **Output**: JSON con `hookSpecificOutput.additionalContext` (preámbulo para Claude principal). Sin output si el hook decide skipear (slash command, trivial, payload puro, error). Bajo el plugin, el dispatcher lo corre con `PYTHONIOENCODING=utf-8` y un timeout de 35 s (el de su `claude -p` es de 30 s), y le pasa su stdout.
- **Defensivo**: ante cualquier falla (red, API, timeout, CLI ausente), `exit 0` silencioso y el prompt pasa raw — nunca bloquea la sesión.
- **Configurable** en la sección `preprocess` de `<datos>/config.json` ([`tooling/config.md`](../tooling/config.md)) y, en sesión, vía `/preprocess full|fast|off` (estado en `<datos>/state/preprocess/`), prefijo `$$` por prompt o env var `CLAUDE_PREPROCESS_MODE`.
- **Excepción a la filosofía "< 100ms"**: documentada explícitamente — la llamada inevitable a `claude -p` con Haiku justifica 13–25 s (medido localmente; el plan estimaba 2–4 s, la realidad fue mayor). Mitigaciones: timeout 30 s, filtros agresivos de skip, modo `off`, activación voluntaria y personal, guard de subsesión interna via env var `NEB_INTERNAL_SUBSESSION` (alias legacy `CLAUDE_PREPROCESS_RECURSION`) que establece en el subproceso — consumida por todos los hooks de sesión vía `hooks/lib/subsession.py`.

### pre-push-changelog (git hook del repo, no Claude Code)

`.git/hooks/pre-push` — git hook nativo del **clon del maintainer**. Se instala una sola vez la envoltura (`cp hooks/pre-push-wrapper .git/hooks/pre-push`), que ejecuta `hooks/pre-push-changelog` del clon principal, también desde un worktree (aunque el del worktree sea más nuevo), y escribe en stderr qué hook corrió; si el clon principal no trae el hook, avisa y no bloquea. Es el **único punto de enforcement bloqueante de neb** — ningún hook del plugin bloquea (todos son inyección/registro/UX).

Valida lo que se publica, no la copia. Por cada ref de la entrada estándar del hook (`<local ref> <local sha> <remote ref> <remote sha>`), extrae el árbol del commit que se empuja a un directorio temporal y corre ahí los gates, con los scripts de ese árbol. Lo que está sin commitear en la copia no cuenta, y un push desde un HEAD separado se valida igual. Los archivos que cambia cada ref salen del diff contra el `remote sha`; en una ref nueva, de los commits que ninguna ref remota tiene. Un borrado o una ref que no cambia archivos no corre gates. El hook mismo sí sale de la copia: cambia con `git pull` sin reinstalar nada, y una edición suya sin confirmar ya rige.

Encadena 7 gates:

1. Integridad de la cadena de imports del arranque (`assemble-startup.py --check`).
2. Términos vetados vía extension point del overlay (`$NEB_WORKSPACE/*/scripts/scan-forbidden-terms.sh`, si existe).
3. Fragmento obligatorio para cambios normativos.
4. Sincronía `CHANGELOG.md` ↔ `changelog.d/`. Su detalle está en [`process/version-control.md`](../process/version-control.md) § "Gate pre-push".
5. Sincronía `plugin.json.version` ↔ `VERSION`.
6. El arranque del núcleo cabe en las partes del `SessionStart` (`neb-bootstrap-context.py --check-size --root <árbol>`). Mide el árbol del commit publicado, no `NEB_HOME`, con una raíz de instalación larga. Falla si el núcleo ocupa más de 8 de las 12 partes, lo que deja lugar al overlay y a la configuración personal, o si pasa de 40,000 caracteres (`NUCLEUS_MAX_CHARS`), el tope que impide que el arranque crezca sin una decisión explícita.
7. Forma única de términos y de citas de sección (`check-style.py --root <árbol>`): sin `change MD` en minúscula, `F<n>` por «Fase <n>» ni `single source of truth`, y toda cita como `§ "Título"`. Los bloques cercados y el código en línea no cuentan. Si el árbol publicado no trae el script, el gate se omite.

## Activación en un proyecto

Con el plugin de Neb no se copian bloques de hooks: el plugin ya los registra (§ "Bajo el plugin de Neb"). Para activarlos en un proyecto, el `<proyecto>/.claude/settings.json` declara la lista en su `env`; [`templates/claude-settings.json.template`](../templates/claude-settings.json.template) y `settings.template.json` traen ejemplos:

```json
{ "env": { "NEB_PROJECT_HOOKS": "save-approved-plan,logbook-sync" } }
```

## Bajo el plugin de Neb

Cuando Neb se instala como **plugin** de Claude Code, su `hooks/hooks.json` registra:

- **El `SessionStart`** (`bootstrap/neb-bootstrap-context.py`): inyecta el arranque ensamblado, en partes.
  - La plataforma topa cada salida de hook en 10,000 caracteres, y lo que pasa de ahí no llega completo a Claude (supuesto R1 de [`methodology/platform-assumptions.md`](../methodology/platform-assumptions.md)).
  - Por eso hay 12 entradas por matcher (`startup`, `clear` y `compact`), que corren al iniciar, tras `/clear` y al compactar; `clear` está sin verificar en sesión interactiva (R1). Cada entrada corre el script con `--part k`.
  - El arranque usa tantas partes como necesite, hasta 12, cada una de 9,000 caracteres o menos y con la cabecera «parte k de n · huella». Las entradas que sobran no emiten nada.
  - Si el arranque no cabe en las 12 partes, la parte 12 termina con un aviso: qué bloques faltan y de qué archivo leerlos.
  - Si el arranque falla con una excepción, el guion, una vez cargado, sale con 0, para que la cadena de intérpretes no lo vuelva a correr con el siguiente, y deja una línea en stderr, que Claude no ve con salida 0 (supuesto R37). La parte 1, fuera de la subsesión interna del corrector, emite en su lugar un aviso de entorno con el tipo y el mensaje de la excepción: el arranque no se inyectó y Claude se lo dice al dev en su primera respuesta. Si el guion falla al cargar sus imports, sale con 1 sin aviso y corre el lado siguiente (§ "Filosofía", «Cross-OS»). `--check-size` conserva su salida de error.
  - Costo: cada sesión carga el arranque completo (el núcleo mide unos 38 mil caracteres, 10–11 k tokens estimados; el overlay y la configuración personal se suman), y las 12 entradas suman entre 0.6 y 1 s al iniciar.
  - No consume stdin.
  - Las partes no abren la base (desde 7.5.0).
- **La entrada de migración** (`bootstrap/neb-migrate.py al-iniciar`): una entrada más, tras las partes en los matchers `startup` y `clear`, con `timeout` 60. Corre lo que la migración guiada puede hacer sola, con un candado entre corridas, y emite su propio aviso, que no es una parte del arranque ([`tooling/migrations.md`](../tooling/migrations.md) § "Dónde corre"). El guion, una vez cargado, sale siempre con 0; si falla al cargar sus imports sale con 1 y corre el lado siguiente (§ "Filosofía", «Cross-OS»). Sin pendientes tarda lo que la detección (unos 0.2 s); la sesión espera a que termine (supuesto R31). Comprueba además los requisitos del intérprete y, si no alcanzan, el aviso encarga ofrecer instalar Python ([`tooling/migrations.md`](../tooling/migrations.md) § "Requisitos del intérprete").
- **La entrada del espacio de trabajo** (`bootstrap/neb-workspace-sync.py al-iniciar`, desde 8.18.0): una entrada más, después de la de migración en los matchers `startup` y `clear`, con `timeout` 15. No toca la red: emite sus avisos, que no son una parte del arranque, y lanza un proceso desacoplado que hace `git fetch` y `git merge --ff-only` sobre el clon del espacio de trabajo (`NEB_WORKSPACE`) y sobrevive a la entrada y a la sesión (supuesto R40 de [`methodology/platform-assumptions.md`](../methodology/platform-assumptions.md)). El guion, una vez cargado, sale siempre con 0. Viene encendida y se apaga con `workspace.sync.enabled: false` en `config.json`: [`tooling/workspace-sync.md`](../tooling/workspace-sync.md).
- **Los hooks opcionales de este README**: `save-approved-plan`, `logbook-sync`, `notify-on-stop`, `notify-on-permission` y `preprocess-prompt`. Hay una entrada por hook, y cada entrada abre con un gate en el shell. Si el hook no está activado, la entrada termina ahí, sin arrancar Python (~50 ms por entrada en Windows). Si está activado, llama a `hooks/neb-hook.py <hook>`. Ese dispatcher lee el JSON del evento y corre el hook con el código del propio plugin: la versión instalada, sin `NEB_HOME`.

**Activación voluntaria**, con dos listas separadas por comas y sin espacios, que se suman:

| Variable | Dónde va | Para qué |
|---|---|---|
| `NEB_HOOKS` | `env` de `~/.claude/settings.json` (todos tus proyectos) o del `settings.local.json` de un proyecto (ahí reemplaza tu lista de usuario: repite los que quieras conservar) | Tus hooks personales: `notify-*`, `preprocess-prompt`, `logbook-sync`… |
| `NEB_PROJECT_HOOKS` | `env` del `.claude/settings.json` versionado del proyecto | Los que el proyecto activa para todo el equipo: `save-approved-plan`, `logbook-sync`… |

- **El valor de proyecto sustituye al de usuario.** En el `env` de Claude Code, una misma variable del proyecto reemplaza a la del usuario. Por eso hay dos variables y el gate evalúa su unión: un proyecto que activa `save-approved-plan` no apaga tus `notify-*`.
- **Para apagar en un proyecto**, redefine la variable en su `settings.local.json`: `"NEB_HOOKS": ""` apaga tus hooks personales ahí, y `"NEB_PROJECT_HOOKS": ""` te excluye de los que activa el proyecto. El marcador `<!-- neb: skip -->` apaga el arranque, no los hooks.
- **Un cambio en estas variables** aplica desde la siguiente sesión.
- **Avisos del arranque.** Avisa de un nombre desconocido o con espacios en las variables, de un arranque que no cupo en las 12 partes (en la parte 12), de un arranque que falló con una excepción una vez cargado el guion (en la parte 1, fuera de la subsesión interna) y de un `NEB_HOME` que apunte al caché del plugin. Esa variable la dejaba un `/wakeup` anterior a 6.14.3, y se ignora. Las partes no abren la base: el aviso de base que el plugin o el clon ya no pueden operar, el de paso de base detenido y el de la migración guiada los emite la entrada de migración ([`tooling/migrations.md`](../tooling/migrations.md) § "Dónde corre"), que también hace la reparación de la mínima compatible del paso 3 que dejó 7.3.0 ([`tooling/migrations.md`](../tooling/migrations.md) § "Paso 3: eje proyecto"). También avisa cuando la actualización automática del plugin no está decidida:
  - **Cuándo sale.** Claude Code trae apagada la actualización automática de un marketplace de terceros (supuesto R28 de [`platform-assumptions.md`](../methodology/platform-assumptions.md)). La decide la clave `autoUpdate` de la entrada del marketplace: la de `extraKnownMarketplaces.<marketplace>` en un archivo de settings y, si ahí falta, la de `plugins/known_marketplaces.json`. De los archivos de settings, Neb solo lee el de usuario. Mientras la clave no esté en ninguno de los dos, el arranque le pide a Claude ofrecerle al dev encenderla, una vez por conversación y solo si hay una persona presente.
  - **Cuándo no sale.**
    - Con la clave en cualquiera de los dos archivos.
    - Si el plugin no corre desde el caché de plugins (`--plugin-dir`, un clon), de cuya ruta salen el marketplace y el dir de configuración (supuesto R27).
    - Si alguno de los dos archivos no se puede leer.
    - Si el settings de usuario no trae la entrada del marketplace, porque ahí `enable` y `disable` no escriben y la oferta no se podría contestar.
    - Si el dir que sale de la ruta del caché de plugins no es el dir de configuración en uso (`CLAUDE_CONFIG_DIR` o `~/.claude`, supuesto R26), como pasa cuando `CLAUDE_CODE_PLUGIN_CACHE_DIR` fija otra raíz `plugins/` o cuando el ayudante se corre a mano con otro `CLAUDE_CONFIG_DIR` que el de la sesión: el settings ya no se deduce de la ruta, y `enable` y `disable` rechazan sin nombrar ningún settings.
  - **Qué hace el arranque.** Solo lee. El aviso mide 800 unidades UTF-16 o menos y va en la parte 1.
  - **`hooks/lib/autoupdate.py`** aplica la decisión, con el OK del dev. Lo que ve el usuario: [`../docs/user-guide.md`](../docs/user-guide.md) § "Mantener Neb al día".
    - `enable` deja `autoUpdate: true` en la entrada del marketplace del settings de usuario; `disable`, `false`; `status` muestra el estado y no escribe.
    - Con `DISABLE_AUTOUPDATER` en su entorno (la app de escritorio lanza así sus sesiones), `enable` deja además `FORCE_AUTOUPDATE_PLUGINS: "1"` en `env`, que aplica a todo marketplace con actualización automática encendida (supuesto R29); `disable` no la quita.
    - Antes de escribir respalda el settings en `settings.json.bak-neb-<AAAAMMDD-HHMMSS>`. Si nada cambia, no escribe. La escritura conserva el contenido, el BOM, los fines de línea y la sangría; un settings minificado queda con sangría.
    - Si el settings no existe o no trae la entrada del marketplace, o si alguno de los dos archivos no se puede leer, rechaza sin escribir y muestra cómo dejarlo a mano.

**Duplicados.** Claude Code no deduplica un hook de plugin contra una entrada de settings. Si activas un hook en estas variables, quita su entrada de tu `settings.json` (las que los templates anteriores a 6.15.0 copiaban desde `$NEB_HOME`), o correrá dos veces. Un maintainer con clon puede conservar sus entradas y no activar las variables; si un proyecto activa por `NEB_PROJECT_HOOKS` un hook que ya tiene como entrada, redefine `NEB_PROJECT_HOOKS` sin ese hook en el `settings.local.json` del proyecto.

**Requisito en Windows: Git Bash** (Git for Windows). Claude Code corre la forma shell de los hooks en Git Bash, y en `sh` en macOS y Linux. Así un solo comando sirve en ambos sistemas (`python … || python3 … || py -3 …`, que en las entradas con gate termina en `|| exit 1`), con el stdin íntegro. Sin Git Bash, Claude Code cae a PowerShell, que no parsea el gate (`case … esac`): las entradas fallan en cada evento, estén activadas o no. En PowerShell 5.1 tampoco parsea el `||` del `SessionStart`; `pwsh` 7 sí lo parsea, y ahí el `SessionStart` corre sin Git Bash (sin verificar). Neb ya requiere Git Bash para los snippets bash de `/wakeup`, `/logbook` y `/pendings-review`.

## Agregar un hook nuevo

1. Escribir la lógica en Python bajo `hooks/` o `hooks/lib/` (defensiva, `exit 0`).
2. Agregar su ruta a `hooks/neb-hook.py`: el nombre y sus eventos en `HOOKS`, y la invocación en `dispatch()`.
3. Agregar su entrada a `hooks/hooks.json` con el mismo gate que las demás. `hooks/tests/test_hooks_json.py` verifica que el gate, el argumento y `HOOKS` coincidan.
4. Documentar en este README.
5. Bump minor.

## Rutas del dev: identidad y escritura

Rige para el código de Neb en `hooks/`, `bootstrap/` y `migrations/` que compara, escribe, mueve o borra rutas del dev.

**Identidad.** Dos rutas son la misma si nombran el mismo archivo en disco. Lo decide `neb_paths.same_path`: grafía igual, `os.path.samefile`, o —si alguna de las dos no existe— el ancestro existente más profundo de cada una es el mismo en disco y el resto de la ruta coincide. Comparar `normcase(abspath(...))` o `realpath` a mano no decide identidad (`realpath` no resuelve una ruta UNC). «Es `~/.claude`» también es una decisión de identidad: `neb_paths.is_legacy_dir`. La regla del nombre de `backup_dir` y `backups_dir` (cualquier carpeta llamada `.claude` usa `neb-backups/`) es aparte: no decide identidad. Límite: en una carpeta de Windows con distinción de mayúsculas activada, dos nombres que aún no existen y solo difieren en mayúsculas cuentan como el mismo. «Está dentro de» también es una decisión de identidad cuando la ruta se escribe, se mueve o se borra: `neb_paths.relative_within`; ahí `relpath` y `startswith` no la deciden.

**Escritura, según el dueño del archivo.** Un archivo de Neb (carpeta de datos, respaldos, estado, caché, candados) no se escribe a través de un enlace que sea o apunte a la carpeta de datos, a una carpeta dentro de ella o al archivo; un enlace que es una carpeta superior de la ruta de datos es del dev y se acepta: [`../tooling/config.md`](../tooling/config.md) § "Carpeta de datos". Un archivo del dev o de Claude Code (`settings.json` y lo que el dev enlace desde sus dotfiles) se escribe en su destino real y el enlace nunca se reemplaza por un archivo regular: uno existente se reescribe con `update_json` de `hooks/lib/usage-tracker.py`; uno que falta se crea en su `realpath`.

**Borrar o podar.** Antes de borrar o podar una ruta del dev, la comparación con lo que se conserva usa `neb_paths.may_be_same`: solo es falsa si las dos rutas existen y `samefile` dice que son distintas; ante cualquier error, no se borra. Todo lo demás (guardas, candados, avisos) usa `same_path`: si no puede decidir, la guarda no se aplica y la operación siguiente falla con su propio error.

**Un solo «es enlace».** `neb_paths.is_link`: symlink, junction o symlink de WSL. Ante un error de lectura distinto de «no existe» responde falso, y la operación siguiente falla con su error real.

**Pruebas.** Quien agrega o cambia código de Neb que borra, poda, muda o reemplaza rutas del dev, toma un candado o aplica una guarda por identidad, lo prueba en un `subTest` por cada variante de `alias_variants` (`hooks/tests/_alias.py`) y declara en la prueba el resultado que toca a cada una. Variante `grafia` (8.3, `subst`, UNC, mayúsculas): se trata como la misma ruta; la operación termina bien y hace lo esperado. Variante `enlace` (symlink, junction): en un archivo de Neb, rechazo si a través del enlace se escribiría o podaría (el enlace es la carpeta de datos configurada, una carpeta dentro de ella o el archivo, o apunta a uno de ellos), y aceptación si a través de él solo se lee y la operación sigue sobre la ruta canónica, o si el enlace es una carpeta superior de la ruta de datos (un ancestro de esa ruta); en un archivo del dev, escritura en el destino con el enlace intacto. Quien omite una variante anota en el registro del REQ cuál omitió y en qué máquina validó.

La suite trae una guarda estática (`hooks/tests/test_identidad_rutas.py`) que falla ante una definición llamada `is_link`, `_is_link`, `same_path`, `_same_path`, `_same_file`, `may_be_same`, `is_legacy_dir` o `_same_spelling` fuera de `neb_paths`, ante una comparación directa con `normcase` o ante un uso de `neb_paths._same_spelling` fuera de `neb_paths` (llamada, referencia o import). Quien necesita una excepción legítima a una definición o a una comparación con `normcase` la declara en la lista de la guarda, con su función y su motivo en una línea (una excepción temporal nombra el REQ que la retira); una excepción que ya no coincide con ningún sitio hace fallar la guarda. La guarda no ve comparaciones a través de otro helper, `relpath`, `startswith`, `basename` ni un acceso dinámico (`getattr`) a `_same_spelling`: eso lo cubren estas pruebas y la revisión.

## Filosofía

- Idempotentes: corren múltiples veces sin efectos secundarios.
- Rápidos: si tardan más de 100ms, mover a proceso async. **Excepción documentada**: `preprocess-prompt.py` opera entre 13–25 s porque invoca `claude -p` (Haiku) — la naturaleza de la corrección lo justifica. Es de activación voluntaria y personal: no afecta a devs que no lo activen.
- Defensivos: ante error, el guion, una vez cargado, sale con 0 y registra a stderr; un hook no bloquea al usuario. Si ningún intérprete corre el guion, la entrada con gate sale con 1, un error que tampoco bloquea (supuesto R37; ver «Cross-OS»).
- Sin secretos: nunca leer/escribir credenciales.
- **Cross-OS**: un solo comando en Git Bash o `sh` (§ "Bajo el plugin de Neb"); `python` corre en Windows y `python3` en Linux/Mac modernos; `py -3`, el lanzador de Windows, corre cuando ni `python` ni `python3` corren el guion. Va con `-3` porque sin versión el lanzador lee el shebang (`#!/usr/bin/env python3`) y, desde 3.11, busca `python3` en el `PATH`: los lanzadores 3.11.0–3.11.7 y 3.12.0–3.12.1 lanzan el alias de la Microsoft Store en vez de descartarlo, y con un `python3.exe` real pero inútil en el `PATH` todo lanzador de 3.11 en adelante vuelve a correr el que acaba de fallar en el lado `python3`. Un lado corre solo si el anterior salió con código distinto de 0, y los puntos de entrada, una vez cargados, salen con 0 en modo hook: el lado siguiente queda para un intérprete que no corre el guion, porque no arranca, no encuentra el guion (sale con 2) o el guion falla al cargar, por un import o porque el intérprete no lo compila, como un Python 2 (sale con 1; [`tooling/migrations.md`](../tooling/migrations.md) § "Requisitos del intérprete"; un Python 2: [`../INSTALL.md`](../INSTALL.md) § "1. Requisitos"). Si ningún lado corre el guion, una entrada con gate sale con 1 (`|| exit 1`): un error que no bloquea y cuyo stderr Claude no ve, salvo tras un `/compact`, cuya salida trae el fallo de `PreCompact` y le llega a Claude en el turno siguiente (observado con `/compact` en `claude -p`; la compactación automática, sin verificar: supuesto R37). Sin ese cierre, la entrada saldría con el código de `py -3`, el último lado: si arranca y no encuentra el guion, con el 2 de Python, y ese 2 impide la compactación en `PreCompact` (la entrada de `logbook-sync`) y le pasa a Claude el error del intérprete en `PostToolUse` (la de `save-approved-plan`); sin `py`, con el código que dé el shell, que no es 2. En `Stop` y en el `UserPromptSubmit` de un plugin, Claude Code toma ese 2 (con `can't open` en stderr) como guion ausente y no bloquea (supuesto R37). `cmd /c py "%VAR%\..."` no propaga el stdin al script. Para una entrada propia de PowerShell en settings sirve `"shell": "powershell"` con `$env:VAR`, como la de `logbook-sync.ps1` (§ "logbook-sync").
