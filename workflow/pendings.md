# Pendientes

Ítems de seguimiento del dev que no bloquean el cierre de un REQ pero piden acción futura. Viven en `neb.db` (`<datos>/neb.db`, en la carpeta de datos de Neb, convencionalmente `~/.neb`; ver [`../tooling/config.md`](../tooling/config.md)), junto con las sesiones pausadas (§ "Sesiones pausadas").

## Dónde viven y cómo se citan

- **Backend:** tabla `pending` de `neb.db`, operada por `hooks/lib/pendings.py` (detalle en [`../tooling/pendings.md`](../tooling/pendings.md)).
- **Alta:** `PD create task "[<slug>] <contexto>"`, sin pedir confirmación al dev. `PD` es `hooks/lib/pendings.py` del núcleo en uso; el skill `pendings-review` trae la forma de resolverlo desde cualquier proyecto.
- **Fechas:** si el dev da una fecha de inicio o de compromiso al pedir el pendiente, Claude la pasa en el alta; si la da después, con `curate`. Si la fecha es relativa («el viernes»), Claude la convierte a la fecha absoluta. Sintaxis y efecto en la prioridad: [`../tooling/pendings.md`](../tooling/pendings.md) § "Fechas de inicio y compromiso". Una fecha futura, además, se programa (§ "Continuación programada").
- **Consulta:** la del dev se sirve por el skill [`pendings-review`](../skills/pendings-review/SKILL.md), que prioriza por banda y por la brújula `compas.md`; el `list` del CLI es acceso de bajo nivel.
- **Cita canónica:** el `[slug]` del pendiente y, si se necesita el número, el `id` de `neb.db` como `PD-<id>`; nunca `#NNN`. Contrato de resolución en [`../tooling/pendings.md`](../tooling/pendings.md) § "Cómo citar un pendiente".
- **Clasificación:** cada pendiente curado lleva un proyecto y un tópico, decididos por el dev; la banda curada manda sobre la brújula. Ver [`../tooling/pendings.md`](../tooling/pendings.md) § "Ejes curados".

## Cuándo Claude lo escribe / lee

- **Escribe**: al cerrar sin confirmación de prod (ver [`../methodology/done-criteria.md`](../methodology/done-criteria.md) § "Confirmación post-entrega") o ítems sin urgencia identificados durante el requerimiento.
- **Hallazgo tangente con sesión hija**: al abrir o proponer la sesión hija de un hallazgo tangente menor, Claude anota además en su pendiente cómo abrirla —el comando o la tarjeta, o el encargo completo si no se pudo abrir—; una oferta que el dev no ha aceptado no deja nota, y la sesión hija no reemplaza el alta ([`../general/operation-modes.md`](../general/operation-modes.md) § "Sesiones hijas").
- **Lee**: cuando el dev pide pendientes o al saludar (ver [communication.md](../general/communication.md)), por el skill `pendings-review`.

## Sesiones pausadas

Una sesión Claude nombrada con `/rename` (supuesto R10 de [`platform-assumptions.md`](../methodology/platform-assumptions.md)) que el dev pausa para continuar después se registra en `neb.db` como pendiente de tipo `session`. Permite recuperar el comando de reanudación sin que el dev recuerde el nombre. Es un pendiente más: se cita, se cura y se consulta como los demás (§ "Dónde viven y cómo se citan").

Esto cubre **reanudar la propia sesión local** (misma máquina); la [bitácora de relevo](logbook.md) además registra las sesiones de esta máquina sin depender del anuncio de pausa. Para continuar en otra máquina, o para que otro dev continúe, el relevo va por git: el `## Relevo` del Change MD ([`changes.md`](changes.md) § "Relevo").

Alta (el `[<slug>]` es el del pendiente, como en el alta de una tarea):

```
PD create session "[<slug>] Sesión pausada <nombre-sesion>: <descripción del hilo, 1–2 líneas>. Reanudar: claude --resume <nombre-sesion>"
```

Si el trabajo de la sesión ya tiene un pendiente abierto —el que cita su Change MD o su `active_*.md`, o uno creado con `recordar-sesion` del skill `pendings-review`—, la pausa se anota en ese pendiente (`PD note <id> "<mismo texto>"`) y no se crea otro. La cita del pendiente (`[slug]` y `PD-<id>`) va en la confirmación al dev; con ella se localiza al reanudar.

Los comandos de reanudación viven en [`process/execution.md`](../process/execution.md) § "Pausar y reanudar la misma sesión Claude".

**Cuándo Claude escribe**: al detectar el anuncio de pausa (ver [`general/communication.md`](../general/communication.md) § "Handoff de sesión").

**Cuándo Claude lo archiva**: al reanudar la sesión pausada, por `--resume`, desde la app, por su mensaje programado o en la corrida que la continúa (paso 5 de [`process/execution.md`](../process/execution.md) § "Retomar una sesión interrumpida"), con `PD archive <id> resolved-otherwise`; o si el dev anuncia descarte explícito, con `PD archive <id> no-longer-applies`. Una pausa anotada en un pendiente existente no lo archiva: Claude anota ahí la reanudación o el descarte y, si la pausa le había puesto fecha de inicio, la quita (`PD curate <id> --inicio -`).

## Continuación programada

**Cuándo.** Al fijarse o moverse una fecha futura para continuar una sesión o hacer una actividad, por el dev o por Claude, en la conversación o en un pendiente (`--inicio`; sin inicio, `--compromiso`). No cuentan una fecha que solo informa, una espera dentro del mismo turno ni lo que ya tiene su propia tarea programada.

**Qué hace Claude**, sin pedir otro OK:

1. Deja la fecha en un pendiente: el que ya lleva el trabajo o uno nuevo (`session` si es continuar la sesión, `task` si es una actividad). Si el pendiente tiene un compromiso anterior a esa fecha, pregunta cuál rige.
2. Crea una tarea programada única, `pd-<id>-<AAAA-MM-DD>`, a la hora que dio el dev o, sin hora, a las 09:00 locales. Si ya existe, no crea otra: si cambió la hora, se la cambia a esa, y lo que cambió de qué toca hacer va en una nota del pendiente. Mecanismo vigente: las tareas programadas de la app de escritorio (supuesto R50 de [`platform-assumptions.md`](../methodology/platform-assumptions.md)).
3. Confirma en una línea la fecha y la hora, la sesión que recibe el mensaje y la cita del pendiente. Si la fecha es solo de compromiso, dice que arranca ese mismo día. Si la acción tiene ventana de horario, avisa que, con la app cerrada a esa hora, corre al abrirla. Si la tarea no quedó guardada en modo automático, avisa que la corrida puede detenerse a pedir un permiso.

**Destino.** La sesión que lleva ese trabajo: la actual (Claude consulta su id) u otra que el pendiente nombre. Si ninguna lo lleva, continúa en una sesión nueva.

**Encargo de la tarea.** Basta sin la conversación y no lleva secretos: cita del pendiente, fecha programada, id y título de la sesión destino, qué toca hacer, repo y rutas que hay que leer, ventana de horario si la hay, y estos pasos:

1. Leer el pendiente. Si está archivado o su fecha ya no es la programada, terminar. Correr tarde no es un cambio de fecha.
2. Consultar la sesión destino:

   | Estado | Qué hace la corrida |
   |---|---|
   | Existe y no está archivada | Le manda el encargo, con lo que las notas del pendiente le cambien, y termina. Un envío en cola o sin confirmar cuenta como enviado: lo reporta y no hace el trabajo |
   | Archivada, borrada (la consulta responde que no existe) o sin destino | La corrida es la sesión nueva: se titula con el tema, lee lo citado y continúa ahí. No desarchiva la anterior |
   | La consulta falla por otra causa | No hace el trabajo; lo reporta |

3. Si la ventana de horario ya pasó, no ejecutar la acción: decirlo y proponer otra fecha.

**Qué no autoriza.** El mensaje es un encargo, no un OK del dev ([`../process/phase-transitions.md`](../process/phase-transitions.md) § "Implementación: propuesta aprobada antes de editar", «Encargo de otra sesión, relevo o pendiente»). La sesión avanza hasta el siguiente gate y ahí pregunta; sin menú de selección, con una lista al cierre. Lo mismo si un permiso la detiene.

**Si la fecha cambia.** Se programa la nueva. La tarea anterior no se toca: termina sola en el paso 1 de su encargo.

**Si no se puede programar.** Si un permiso lo niega, Claude le pide al dev autorizarlo. Sin esa autorización, o si la interfaz no trae tareas programadas o no deja crearlas desde esa corrida, el pendiente conserva su fecha y Claude dice que ese día no continuará solo.
