# Guía del usuario — adoptar y extender Neb

Cómo poner Neb a trabajar en tu equipo: instalarlo, montar tu capa propia y definir tu primer profile — todo **sin tocar el núcleo**. Para entender *cómo funciona Neb* por dentro, ver [how-it-works.md](how-it-works.md).

## Instalar

Neb se instala como **plugin de Claude Code** — no requiere clonar el repo ni correr instaladores. En Windows requiere **Git for Windows (Git Bash)**: Claude Code corre ahí los hooks del plugin, y sin él fallan en cada evento (ver [`hooks/README.md`](../hooks/README.md) § "Bajo el plugin de Neb").

**La vía corta** es pedírselo a Claude con este prompt. Sirve para instalar, reinstalar o ponerte al día:

```
Instala o actualiza Neb siguiendo https://raw.githubusercontent.com/stradinov/neb/main/INSTALL.md
```

Claude sigue [`INSTALL.md`](../INSTALL.md): revisa los requisitos, detecta si ya tienes el plugin (con cualquier marketplace, `neb@<marketplace>`), compara tu versión con la última publicada y te ofrece instalar o actualizar. Solo clona el repo si vas a contribuir.

**A mano**, desde Claude Code:

```
/plugin marketplace add stradinov/neb
/plugin install neb@neb
```

Luego escribe `/wakeup` — el recorrido conecta o monta tu espacio de trabajo (vía `setup-workspace.sh`) y te guía por los pasos de abajo. Un hook `SessionStart` inyecta el arranque de la metodología en cada sesión; los skills, agents y commands del plugin se auto-descubren.

> El modelo de **clonar el repo + correr `bootstrap/install.sh`** fue **eliminado en 3.0.0** (obsoleto desde 2.0.0) como vía de uso. El clon solo es necesario para **contribuir al núcleo** (ver [Contribuir al núcleo](#contribuir-al-núcleo)).

El plugin no se actualiza solo hasta que lo decidas: ver [Mantener Neb al día](#mantener-neb-al-día).

## Mantener Neb al día

Según la documentación de Claude Code, la actualización automática viene **apagada** en los marketplaces de terceros, y el de Neb es uno de ellos. Mientras no la enciendas, tu instalación se queda en la versión que instalaste. La misma documentación no da a `marketplace.json` un campo para encenderla: la decides tú, una vez por máquina. Según la misma documentación, la decisión es del marketplace, no del plugin: si recibes Neb por un marketplace que trae otros plugins, también esos se actualizarán solos.

**Encenderla.** Hay tres vías:

- **Aceptar la oferta.** Mientras no hayas decidido, Claude te ofrece encenderla al cierre de su primera respuesta. Con tu OK, corre el ayudante del plugin (abajo). Si la rechazas, queda apagada y la oferta no vuelve. La oferta sale solo si tu settings ya trae la entrada del marketplace, que es donde se escribe la decisión.
- **El interruptor «Enable auto-update»** de `/plugin`, pestaña Marketplaces. Según la documentación de Claude Code, escribe esa misma clave, y queda oculto con `DISABLE_AUTOUPDATER=1` mientras no exista `FORCE_AUTOUPDATE_PLUGINS=1`; es el caso de la app de escritorio (abajo).
- **A mano**, en tu `~/.claude/settings.json`. La entrada del marketplace lleva `"autoUpdate": true`. Esa entrada la crea `claude plugin marketplace add` (con `/plugin marketplace add` no se ha comprobado); si no la tienes, agrégala completa:

  ```json
  "extraKnownMarketplaces": {
    "neb": {
      "source": { "source": "github", "repo": "stradinov/neb" },
      "autoUpdate": true
    }
  }
  ```

**Qué esperar con la actualización automática encendida.**

- Después de tu primer mensaje en una sesión interactiva, Claude Code espera hasta diez minutos y actualiza en disco los plugins de los marketplaces con actualización automática encendida. La sesión abierta sigue con la versión que cargó; la nueva rige desde la **siguiente sesión**, o antes con `/reload-plugins` (según la documentación de Claude Code; en la app de escritorio se observó a los 7 minutos).
- Recibes **cada versión que se publica**; hoy no hay un canal estable aparte. Si prefieres elegir el momento, déjala apagada y actualiza a mano.
- **En la app de escritorio** se observó que las sesiones corren con `DISABLE_AUTOUPDATER=1` (versión 2.1.325). Según la documentación de Claude Code, esa variable apaga toda la actualización automática de plugins y oculta el interruptor, salvo que exista `FORCE_AUTOUPDATE_PLUGINS=1`. Esta última la vuelve a encender para **todos** tus marketplaces con actualización automática encendida, no solo para el de Neb. Cuando aceptas la oferta desde la app, el ayudante la agrega al bloque `env` de tu settings. No se ha probado si la actualización corre sin ella. A mano: `"env": { "FORCE_AUTOUPDATE_PLUGINS": "1" }`.

**Pedírselo a Claude**: el mismo prompt de [Instalar](#instalar) revisa tu versión contra la última publicada, te resume qué cambia y te ofrece actualizar.

**Actualizar a mano**, con la actualización automática apagada o para no esperar:

```
claude plugin marketplace update neb
claude plugin update neb@neb
```

**Máquinas con sesiones no interactivas** (servidores, CI, tareas programadas): deja `"autoUpdate": false` en la entrada del marketplace. El plugin no cambia de versión sin que lo decidas y el arranque deja de traer la oferta.

**Ver el estado y cambiar de opinión.** Lo más simple es pedírselo a Claude («enciende la actualización automática de Neb», «apágala»). Claude corre el ayudante, que vive en el plugin instalado: `<dir de configuración>/plugins/cache/<marketplace>/neb/<versión>/hooks/lib/autoupdate.py` (el dir de configuración es `~/.claude`, salvo que uses `CLAUDE_CONFIG_DIR`). Si `CLAUDE_CODE_PLUGIN_CACHE_DIR` lleva los plugins fuera de tu dir de configuración, el ayudante no ubica tu settings y no escribe: decide a mano o con el interruptor. También lo corres tú, con Python; pon en la terminal el mismo `CLAUDE_CONFIG_DIR` que tu sesión de Claude Code, o ninguno si tu sesión no lo usa, porque si no coincide el ayudante no escribe:

```
python <ruta>/hooks/lib/autoupdate.py status     # el estado y qué archivo lo decide; no escribe
python <ruta>/hooks/lib/autoupdate.py enable     # la enciende
python <ruta>/hooks/lib/autoupdate.py disable    # la apaga
```

- `enable` y `disable` solo escriben tu settings de usuario, y antes dejan al lado un respaldo `settings.json.bak-neb-<fecha>-<hora>`. Para revertir, restaura ese respaldo o cambia la clave. El contenido del settings se conserva; si el archivo estaba minificado, queda con sangría.
- Para cambiar de opinión sirve cualquiera de las tres vías. Según la documentación de Claude Code, la clave de tu settings manda sobre la de `plugins/known_marketplaces.json` y el interruptor escribe las dos; eso no se ha probado con Neb.
- `disable` no quita `FORCE_AUTOUPDATE_PLUGINS`. Bórrala a mano si ningún otro marketplace la necesita.
- Si tu settings no trae la entrada del marketplace, el ayudante no escribe nada y te muestra el bloque para agregarla a mano.

**Qué pasa con tu base al actualizar** (desde 6.48.0). Tus pendientes y tu bitácora viven en `neb.db`, en la carpeta de datos de Neb: `~/.neb`, o la que fijes con `NEB_DATA` ([`tooling/config.md`](../tooling/config.md)). Hasta 7.x vivían en `~/.claude`; al actualizar a 8.0.0, la migración guiada del inicio de sesión los muda sola, con respaldo. Cuando una versión cambia el esquema de esa base, el cambio corre solo en la primera conexión de la versión nueva, sin que tengas que hacer nada:

- Si el cambio borra o reescribe datos, Neb copia antes la base, verificada, a `backups/` de la carpeta de datos y conserva la última copia de cada paso.
- Plugin y clon (si tienes `NEB_HOME`) pueden tener versiones distintas: los dos operan la base mientras la entiendan. Si uno ya no la entiende, no la toca, sus comandos responden `base-incompatible` y el aviso de migración al iniciar la sesión te dice cuál actualizar.
- `py <ruta>/bootstrap/neb-migrate.py status` muestra la versión de esquema de tu base y del código, si algo detiene un cambio y qué respaldos hay.
- Para volver a una versión anterior: regresa primero plugin y clon, y después `neb-migrate.py restore <respaldo>`. Detalle en `tooling/migrations.md`.

**Cuando una versión pide configurar tu máquina** (desde 6.49.0). Algunas versiones piden algo más que cambiar la base: quitar una clave de tu `settings.json` o una variable de entorno que ya no se usa. Eso es una **migración guiada**:

- Al abrir sesión (desde 7.5.0), Neb corre solo lo que deja con qué deshacerlo (p. ej. quitar una clave no secreta de `settings.json`, guardando el par quitado en `backups/` de la carpeta de datos) y Claude te dice en una línea qué aplicó. Lo que necesita que nadie más tenga la base abierta se reintenta solo en las siguientes sesiones, sin pedirte que cierres nada.
- Lo que no deja respaldo, como quitar un token o una variable de entorno, Claude te lo pregunta en esa misma sesión, en un solo menú: aplicarlo, no aplicarlo (deja de ofrecerse) o después. Ya no hace falta abrir otra sesión; `/neb:migrate` sirve para reintentar en el momento.
- Las sesiones y terminales que ya estaban abiertas conservan en su entorno las variables quitadas hasta que las reinicies.
- A mano: `neb-migrate.py status` lista lo pendiente, `apply --guiados` corre lo que corre solo (`apply` a secas, solo los pasos de base), `apply --include <id>` un paso que pide tu OK y `skip <id>` guarda tu «no».

**Tu espacio de trabajo se actualiza solo** (desde 8.18.0). Al iniciar sesión, Neb pone al día en segundo plano el clon de tu espacio de trabajo (`NEB_WORKSPACE`): hace `git fetch` de la rama en la que está y avanza solo si puede hacerlo sin tocar nada tuyo (`git merge --ff-only`). Ya no hace falta un `git pull` para recibir lo que publicó tu equipo.

- La sesión no espera: lo que llega rige desde la siguiente sesión, y Claude te avisa en una línea cuando llegaron cambios al arranque, a skills, agentes, comandos o instrucciones de Claude, o archivos que no son documentos.
- Si tu clon tiene commits sin publicar o cambios locales que chocan con lo que llega, no lo toca y Claude te lo dice una vez.
- Los hooks de git de tu clon corren como en un `git pull` manual. Quien puede escribir en el remoto de tu espacio de trabajo decide qué instrucciones y qué guiones llegan a tu máquina.
- Para apagarlo, pídeselo a Claude («apaga la sincronización del espacio de trabajo») o deja `"workspace": { "sync": { "enabled": false } }` en tu `config.json`. Detalle en `tooling/workspace-sync.md`.

## Conectarse al espacio de trabajo del equipo

Si tu equipo ya tiene un **repositorio del espacio de trabajo** (overlay + `changes/` + `personal/` centralizados), no creas nada: lo conectas. Tres pasos:

```
/plugin marketplace add stradinov/neb      # + /plugin install neb@neb (una vez)
git clone <repo-workspace-del-equipo> && cd <repo>
/wakeup
```

`/wakeup` detecta que el clon ya es un espacio de trabajo (marcadores estructurales: `*/overlays/detect-profile.local.sh` — el mismo criterio que usa el hook en tiempo de ejecución) y ofrece **conectarlo**: establece `NEB_WORKSPACE` en tu `settings.json` y crea tu `personal/<usuario>.md` si falta. El paso final es **abrir una sesión nueva** de Claude Code: ahí el hook ya inyecta el arranque con el overlay de tu equipo.

## Montar tu overlay

`neb` es el núcleo y lo consumes vía el plugin instalado. Lo tuyo —profiles de dominio, agents/skills propios, preferencias— vive en una capa aparte (*overlay*), **nunca dentro de `neb/`**, para poder actualizar el núcleo (el plugin) sin conflictos. Montar el overlay es el **paso mínimo para usar Neb**: sin él no tienes dónde definir tu primer profile.

El overlay es un directorio propio (`overlay/`, `personal/`, `changes/`) en tu repo de gobernanza o en tu espacio de trabajo; no necesita ser un subtree de `neb/` para usar Neb. El recorrido `/wakeup` lo monta por ti vía `setup-workspace.sh`.

```
tu-workspace/
├── overlay/    ← tus profiles/agents/skills de dominio
├── personal/   ← tu config personal (gitignored por defecto)
├── changes/    ← tus change MDs
└── CLAUDE.md   ← importa tus profiles de dominio (el arranque del núcleo lo inyecta el plugin)
```

> El layout con `neb/` como **subtree** del repo y el flujo `git subtree add/pull/push` corresponden al modelo de **contribución al núcleo**, no de uso — ver [Contribuir al núcleo](#contribuir-al-núcleo).

### Configurar el entorno

El recorrido `/wakeup` ejecuta el script de configuración por ti (idempotente — seguro de repetir, sirve para restablecimiento o migración). El script (`setup-workspace.sh`, viene con el plugin) crea lo que falte (`overlay/`, `personal/`, `changes/`) y establece las variables en `~/.claude/settings.json` (merge no-destructivo). Con solo el plugin establece `NEB_WORKSPACE`: `NEB_HOME` no hace falta, porque el plugin resuelve su propio directorio en cada sesión, y fijar el del caché, que es uno por versión, dejaría a Neb en esa versión después de un update.

| Variable | Apunta a | Para |
|---|---|---|
| `NEB_HOME` | el clon de neb (solo si el núcleo viene de un clon) | arranque, templates y bootstrap del núcleo desde el clon. Se ignora si apunta al caché del plugin |
| `NEB_WORKSPACE` | la raíz de tu espacio de trabajo de gobernanza | tu overlay, `personal/`, `changes/` |
| `NEB_HOOKS` / `NEB_PROJECT_HOOKS` | listas de hooks opcionales (las agregas tú; `/wakeup` no las toca) | activar los hooks que registra el plugin: la bitácora (ver [Retomar y relevar trabajo](#retomar-y-relevar-trabajo-bitácora-de-relevo)), los avisos sonoros, el corrector de prompts, `guard-git-add`, que niega un `git add -A` y pide agregar por nombre, o `guard-menu-actor`, que le regresa a Claude un menú en español donde no queda claro quién actúa, para que lo reescriba antes de que lo veas. Lista y detalle: [`hooks/README.md`](../hooks/README.md) § "Hooks disponibles" |
| `NEB_DATA` | (opcional; la declaras tú, `/wakeup` no la toca) una ruta absoluta para la carpeta de datos de Neb; sin ella, `~/.neb` | tus pendientes, tu bitácora, `compas.md` y `config.json`. Decláralo como variable de entorno de tu sistema, no solo en `settings.json`, para que una terminal fuera de Claude Code vea la misma carpeta ([`tooling/config.md`](../tooling/config.md) § "Carpeta de datos") |

Abre una **sesión nueva** de Claude Code para que surtan efecto (settings.json se lee por sesión). El script detecta un overlay preexistente y no lo pisa; el flag `--overlay <nombre>` solo nombra uno nuevo si no hay ninguno (por defecto `overlay`).

## Definir tu primer profile

Un *profile* concreta Neb para un tipo de proyecto (comandos de build, convenciones de commit, proceso de deploy, revisores aplicables) — es lo que hace a Neb útil para tu dominio. Materialízalo en **tu overlay**, no en `neb/`.

```bash
bash bootstrap/init-profile-subproject.sh <nombre>
```

Genera la estructura base con los archivos mínimos. Referencia completa: [`methodology/profiles.md`](../methodology/profiles.md).

Definir un profile **puede implicar** crear capacidades de apoyo:

### Skill de apoyo al profile

Un skill carga conocimiento de dominio cuando Claude lo necesita (mapas de código, convenciones específicas, resolución de problemas).

1. Crear `skills/<nombre>/SKILL.md` con los campos `name` y `description`.
2. Agregar archivos de contenido y scripts si aplica.
3. Registrar en `skills/README.md` y en el profile correspondiente.

El agente los descubre automáticamente.

### Agentes revisores del profile

Un profile puede definir revisores adversariales propios (por dimensión: seguridad, datos, convenciones) que actúan en el plan-review.

1. Crear `agents/<nombre>.md` con los campos `name`, `description`, `tools` y `model: inherit`, sin `effort`. Así el revisor corre con el modelo y el esfuerzo de tu sesión aunque tengas definida la variable `CLAUDE_CODE_SUBAGENT_MODEL`.
2. El cuerpo constituye el prompt de sistema del rol.

Los agents se auto-descubren del plugin: basta con crear el `agents/<nombre>.md`. Tras agregarlo, `/reload-plugins` lo carga sin reiniciar; en una sesión nueva ya quedan disponibles.

## Versionar tu configuración personal

`personal/<usuario>.md` guarda tus preferencias, atajos y overrides individuales (qué son y su contrato "estrecha o agrega, nunca relaja": ver [how-it-works](how-it-works.md) § "Personalización sin modificar el núcleo" y [`methodology/personal-vs-team.md`](../methodology/personal-vs-team.md)). Viene **ignorada por Git** — tu configuración no se publica ni sale del plugin.

Si quieres versionarla (respaldo, portabilidad entre máquinas), quita la regla `personal/` de **tu** `.gitignore` (no del de `neb/`) y haz commit de ella en tu repo privado. Excluye binarios (`*.wav` y similares). Sus cambios se trazan con el commit normal; no llevan Change MD.

## Tu configuración de Neb (`config.json`)

Los sonidos de aviso, el corrector de prompts y el idioma de la conversación (variedad, registro, tuteo o usted, voseo, extranjerismos) se configuran en un solo archivo, `config.json`, en la carpeta de datos de Neb (`~/.neb`, o la que fijes con `NEB_DATA`). No vive en tu espacio de trabajo ni se versiona. Lo más simple es pedírselo a Claude («háblame de usted», «apaga el sonido de fin de turno»); a mano, edita el archivo o usa `neb_paths.py set`. Esquema, valores y comandos: [`tooling/config.md`](../tooling/config.md).

Lo que antes declarabas en tu `personal.md` sobre variedad, registro o voseo pasa a la sección `language` de `config.json`: si los dos dicen algo distinto, gana `config.json`. Para un solo proyecto, la perilla en `<proyecto>/.claude/personal.md` sigue ganando en ese proyecto.

## Modos de operación: cuántos OK te pide Claude

Por omisión Neb opera en **modo normal**: Claude te pide cada OK que las reglas marcan (el del plan, cada commit de código, el push, la entrega, el cierre). Hay dos modos más, que declaras tú:

- **Desatendido** (`unattended`): das un solo OK, el del plan. Con él, Claude confirma, publica, entrega y cierra sin volver a preguntar, y abre sesiones hijas para analizar los hallazgos tangentes. Sirve para dejar correr un requerimiento sin estar presente.
- **Customizado** (`custom`): eliges qué OK conservas, clave por clave; por ejemplo, todo cubierto menos la entrega.

Cómo declararlo: en el prompt («hazlo en modo desatendido»), para esa sesión, o en la sección `operation` de `config.json`, para todas ([`tooling/config.md`](../tooling/config.md) § "Sección operation"). El overlay de tu equipo puede fijar OK que se piden en cualquier modo.

Qué esperar:

- Claude anuncia el modo y presenta el plan con la línea `**Modo de operación:**` y la sección `## Alcance del OK`: las suposiciones que tomó en lugar de preguntarte y las acciones irreversibles que prevé. El menú te deja aprobarlo en ese modo o en modo normal.
- Los gates corren igual (revisores, pruebas). Si algo pide una decisión que solo tú puedes dar, en modo desatendido Claude detiene ese tramo, deja un pendiente, sigue con lo demás y te trae la decisión en su reporte final; en modo customizado te la pregunta en su momento.
- Lo que Claude hizo sin preguntar queda marcado «(modo)» en el registro del requerimiento.
- El modo de permisos de Claude Code es aparte: Neb deja de pedir sus OK, no los de la plataforma.
- En modo desatendido, una entrega puede llegar a producción sin que nadie la revise: decláralo solo donde aceptes ese riesgo.
- En modo desatendido, el OK del plan cubre también los OK que te reservaste en tus reglas personales, salvo la regla que diga «también en modo desatendido» o que lo digas en el prompt.

Regla completa: [`general/operation-modes.md`](../general/operation-modes.md).

## Retomar y relevar trabajo (bitácora de relevo)

Cuando una sesión queda a medias —tokens agotados o un corte de luz o de red— la **bitácora de relevo** te deja retomarla. Es **opcional**: el plugin registra el hook `logbook-sync`, y tú lo activas agregándolo a `NEB_HOOKS` en el bloque `env` de `~/.claude/settings.json`:

```json
{ "env": { "NEB_HOOKS": "logbook-sync" } }
```

Con eso aplica a todos tus proyectos, desde la siguiente sesión. Para activarlo solo en un proyecto para todo el equipo, usa `NEB_PROJECT_HOOKS` en su `.claude/settings.json` versionado. Corre con el código del plugin instalado, sin `NEB_HOME`. En Windows requiere Git Bash (Git for Windows). Los demás hooks opcionales (`save-approved-plan`, `notify-on-stop`, `notify-on-permission`, `preprocess-prompt`, `guard-git-add`, `guard-menu-actor`) se activan igual: ver [`hooks/README.md`](../hooks/README.md) § "Bajo el plugin de Neb". Si tu `settings.json` todavía invoca hooks desde `$NEB_HOME` (templates anteriores a 6.15.0), quita esas entradas al activarlos, o correrán dos veces.

El hook registra tu trabajo en una bitácora local (SQLite, `neb.db` en la carpeta de datos de Neb) en cada cierre de turno, sin que tengas que anunciar la pausa. Pide Python 3 con SQLite 3.35.5 o superior (en Windows, Python 3.12 o superior lo trae). Si el tuyo no alcanza, al iniciar sesión Claude te lo dice y, en Windows, te ofrece instalar Python 3.14 con `winget`; rige al reiniciar Claude Code.

Con el comando `/logbook`:

- **`/logbook`** — lista tus trabajos a medias (con REQ y sesiones exploratorias) con su contexto.
- **`/logbook retomar <id>`** — reconstruye el contexto: para un REQ, abre una sesión nueva en su rama con su Change MD, su `## Relevo` y su plan aprobado (vale en la máquina que lo capturó); para una exploración, te entrega el `claude --resume`.
- **`/logbook retomar <ruta-del-Change-MD>`** — cuando el REQ no tiene trabajo en tu bitácora (lo empezaste en otra máquina, o lo dejó otro dev): lee el Change MD, su `## Relevo` y su plan aprobado, y continúa desde ahí ([`skills/logbook/SKILL.md`](../skills/logbook/SKILL.md)).
- **`/logbook renombrar <id> <nuevo-slug>`** — renombre gobernado del REQ en tu bitácora.
- **`/logbook vincular <ruta>`** — vincula un REQ en tu bitácora local a partir de su Change MD (escribir el Change MD ya lo vincula); con `--repo <dir>` declaras otro repo del REQ, uno por llamada.
- **`/logbook traza <nombre>`** — muestra los commits publicados con trailer `Req:` (o `Confirmacion-autonoma:`) en los repos declarados del REQ, leídos de git al consultar, y las sesiones de esta máquina que lo trabajaron, con su transcript. Sin nombre, lista tus REQ vinculados.
- **`/logbook desvincular <id|nombre|ruta>`** — quita un REQ vinculado por error, con sus repos y sesiones; para corregir un repo mal declarado, desvincula y vuelve a vincular. Todo queda en tu bitácora local ([`workflow/logbook.md`](../workflow/logbook.md) § "REQ vinculado").

La bitácora es **local** (tu máquina) y no se publica a ningún lado. Para continuar en otra máquina, o para que otro dev siga tu trabajo, el relevo va **por git**: escribe el `## Relevo` del Change MD y entrega el registro con su plan aprobado; quien continúa corre `/logbook retomar <ruta-del-Change-MD>` en su clon ([`workflow/changes.md`](../workflow/changes.md) § "Relevo").

**Privacidad**: la bitácora vive solo en tu máquina. De tus conversaciones guarda el resumen de cada sesión exploratoria (su primer mensaje, recortado a 120 caracteres) y la ruta de su transcript. Detalle: [`workflow/logbook.md`](../workflow/logbook.md) y [`tooling/logbook.md`](../tooling/logbook.md).

## Contribuir al núcleo

Lo anterior cubre **usar** Neb. **Contribuir al núcleo** —corregir o extender lo que vive en el repo neb, no tu overlay— requiere un **clon normal del repo**, separado de tu espacio de trabajo:

```bash
git clone https://github.com/stradinov/neb ~/neb   # o donde prefieras
```

**Sin permiso de escritura en el repo** aportas por pull request: sin fragmento de CHANGELOG, sin incremento de versión y sin instalar el hook `pre-push`. Si la mejora sale de la retroalimentación de un requerimiento (Fase 9), Claude prepara el pull request contigo; el procedimiento y las reglas están en [`process/upstream-contribution.md`](../process/upstream-contribution.md) y en [CONTRIBUTING](../CONTRIBUTING.md).

**Como mantenedor** (con permiso de escritura) instalas además la envoltura de los gates del pre-push:

```bash
cp ~/neb/hooks/pre-push-wrapper ~/neb/.git/hooks/pre-push
```

Flujo del mantenedor: editas en el clon, fragmento de CHANGELOG (`changelog.d/<version>.md` + `bootstrap/assemble-changelog.py`), cada commit con su trailer ([`process/version-control.md`](../process/version-control.md) § "Trailer `Req:` — del commit al REQ"; el pre-push lo exige) y `git push` directo. Para **dogfoodear** tus cambios antes de publicarlos, apunta `NEB_HOME` al clon (el hook `SessionStart` prefiere `NEB_HOME` sobre el caché del plugin) o corre `claude --plugin-dir <clon>`. Los hooks opcionales activados con `NEB_HOOKS` corren siempre el plugin cargado: para probarlos desde el clon, usa `--plugin-dir`. Ojo: si el clon trae un paso de base nuevo, la primera conexión lo aplica a tu `neb.db`; y desde 7.5.0, con `--plugin-dir`, cada inicio de sesión corre solos los pasos guiados del clon que dejan con qué deshacerlos (también los de una migración en desarrollo, sin publicar) sobre tu carpeta de datos, tu `~/.claude` y tu configuración. Para probar un paso de base o una migración guiada sin tocarlos, usa un home temporal (`HOME` y `USERPROFILE`) con una copia de la base y `NEB_DATA` vacía: si la tienes declarada, la carpeta de datos seguiría siendo la tuya aunque cambies el home. En una sesión `claude -p`, el home temporal no va en el entorno del proceso, porque, sin `CLAUDE_CONFIG_DIR`, la CLI no encontraría tu inicio de sesión en la cuenta (el de `/login`): el montaje está en [`../profiles/self-applied/deployment.md`](../profiles/self-applied/deployment.md) § "Sesión desechable".

El clon del núcleo y tu espacio de trabajo son repos **independientes**: el núcleo se actualiza con `git pull` sin tocar lo tuyo. La envoltura instalada ejecuta `hooks/pre-push-changelog` del clon, así que el hook `pre-push` se actualiza con `git pull` sin reinstalarlo. (El layout histórico de `neb/` como `git subtree` dentro de un repo de gobernanza sigue siendo posible, pero ya no es el camino recomendado — un clon separado es más simple y el push no requiere `subtree split`.)

### Cómo se redactan los MDs (modos de redacción)

El calibre de un texto depende de su **consumidor**. Esto es una guía ilustrativa; la fuente canónica es [`methodology/principles.md`](../methodology/principles.md) § "Lineamientos para editar MDs" (criterio de corte por consumidor + suficiencia).

| Modo | Consumidor | Dónde | Calibre |
|---|---|---|---|
| **Normativa** | el agente (aplica el lineamiento) | `general/` · `methodology/` · `process/` · `workflow/` | Austera: criterio de corte estricto + suficiencia mínima (una regla enuncia condición · acción · consecuencia) |
| **Explicativa** | humano que entiende la mecánica | [`how-it-works.md`](how-it-works.md) | Suficiencia; admite contexto y diagramas |
| **Adopción** | humano que adopta o extiende | este archivo · `README.md` | Suficiencia + ejemplos y analogías moderadas |

Los modos **no relajan** la austeridad de la normativa: nombran cuándo un texto de cara al humano admite legítimamente más contexto. La austeridad (no escribir lo que no cambia conducta) y la suficiencia (no cortar lo que el consumidor necesita) son los dos límites.
