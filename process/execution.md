# Implementación

Estándares de implementación, plan mode, gate de cierre de Fase 4, incidencias.

## Insumos de contexto (Fase 4)

Al implementar en un proyecto cuyo profile tiene un skill asociado (ver `profiles/<profile>/skills.md`), consultarlo antes de modificar código para:

- Mapear callers/dependientes antes de tocar un método o campo compartido (convención de `personal/<usuario>.md`).
- Identificar el patrón de override correcto si se toca código del core/upstream.

## Estándares

Los estándares de código (baseline: sin comentarios salvo WHY no obvio, sanitizar en fronteras, sin features/refactors no pedidos, sin backwards-compat innecesario) viven en [`../methodology/coding-standards.md`](../methodology/coding-standards.md); cada profile los concreta en `profiles/<profile>/conventions.md`. Al terminar la implementación: lista de archivos modificados con una línea por cambio.

## Plan mode

- Solo acciones read-only y edición del archivo de plan.
- Cierra con `ExitPlanMode` (aprobación del usuario).
- Un plan aprobado en plan mode lo deja el hook `save-approved-plan`, si está activado, en `<datos>/approved-plans/`, el lugar de caída de [workflow/approved-plans.md](../workflow/approved-plans.md) § "Path" (supuesto R2 de [`platform-assumptions.md`](../methodology/platform-assumptions.md)); al crear el Change MD, Claude lo mueve a `changes/plans/` del repo. Si tras `ExitPlanMode` no hay un archivo nuevo ahí, Claude lo escribe directo en el repo con `Write`, igual que los aprobados conversacionalmente (media/alta) (ver [workflow/approved-plans.md](../workflow/approved-plans.md)).

Usar plan mode cuando: el cambio toca múltiples archivos, hay decisiones arquitectónicas, o conviene ver el plan antes de gastar tiempo en código.

NO usar para: bug fix de una línea, renombres triviales, tareas exploratorias.

## Confirmación del cambio en Fase 4

Antes de cada confirmación del cambio que toque el entregable del proyecto destino, Claude espera OK explícito del dev, salvo las excepciones declaradas (entre ellas la confirmación autónoma, que solo el adoptante activa, y lo que el OK del plan cubre en un modo de operación: [`../general/operation-modes.md`](../general/operation-modes.md)). La regla canónica (alcance, granularidad, excepciones) vive en [`change-control.md`](change-control-gate.md) § "Autorización de la confirmación del cambio"; su concretización git (qué es un `git commit`, exclusiones de gobernanza) en [`process/version-control.md`](version-control.md).

## Plan dividido

Si el plan aprobado trae `**División:** <n> partes`, la sesión que lo planeó abre, recibe y junta las partes según [`plan-division.md`](plan-division.md) § "Ejecución", y el gate de cierre de abajo corre sobre el diff entero del REQ, con las partes ya juntas. La sesión que recibe una parte por encargo lee ese archivo antes de editar.

## Cierre de Fase 4 (gate de subagente)

Antes de declarar Fase 4 terminada y transicionar a Fase 5, el rol principal (persona) invoca al menos un subagente del profile como gate adversarial del **artefacto implementado** — no del plan. El subagente recibe un briefing explícito con el artefacto final usando la misma plantilla que Fase 3 (ver [`process/plan-review.md`](plan-review.md) § "Plantilla de briefing"), adaptando la sección "Plan propuesto" para describir el artefacto producido. Con este gate abierto solo se avanza por la salida de «Corte por convergencia», «Cuándo va el menú», o, si la rama del REQ se actualizó con la principal, con la pasada que vale para los dos gates, en el paso 6 de [`version-control.md`](version-control.md) § "Integración a la rama principal", «La principal avanzó».

**Condición de paso**: cero hallazgos abiertos — cada hallazgo corregido y re-revisado por un subagente del profile, corregido como menor, descartado con OK del dev o anotado como defecto anterior al REQ con su pendiente — y la última pasada del gate sobre el diff entero del entregable («Diff entero antes de cerrar»).

**Pasada**: los revisores que corren sobre un mismo estado del entregable, uno o varios, sin correcciones entre uno y otro. Va sobre el diff entero cuando corren los revisores del profile que esa fase despacha para lo que el diff toca, según la matriz ([`roles-invocation.md`](roles-invocation.md) § "Cobertura mínima por fase") y el `roles.md` del profile (el `context-completeness-reviewer`, transversal, sigue su propia condición), y entre todos lo revisan entero, cada uno en su dimensión. Los reportes de una pasada que señalan el mismo defecto en el mismo lugar cuentan como un hallazgo, anotado con todos los roles que lo levantaron; si sus marcas difieren, vale la de fondo.

**Corrección menor**: la corrección de un hallazgo no pide por sí sola otra pasada de este gate cuando cumple tres condiciones:

- el revisor dejó en su reporte el texto literal que la corrige;
- el rol principal lo aplica sin cambiarle nada, y lo corregido no tiene dependientes que ese texto deje sin actualizar ([`../methodology/principles.md`](../methodology/principles.md) § "Suposiciones explícitas antes de afirmar", «Corrección de un artefacto del REQ»);
- la corrección no toca el entregable: cae solo en el registro del REQ, en el texto de su evidencia (no en sus guiones ni en sus datos), en el changelog o en el mensaje del commit.

El rol principal la anota en el registro como aplicada sin re-revisión. Si falta una condición, rige la re-revisión. Bajo la confirmación autónoma, una corrección menor sin re-revisar no cumple la condición 2 de su piso: el rol principal la re-revisa o pide OK al confirmar ([`change-control-gate.md`](change-control-gate.md) § "Autorización de la confirmación del cambio (Fase 4)").

**Corte por convergencia**: el gate no tiene tope de pasadas, pero el rol principal no lanza otra por su cuenta cuando una pasada sobre el diff entero del entregable no trae hallazgos de fondo sobre el entregable. Si esa pasada no deja nada abierto, o todo lo que dejó se cierra como corrección menor, el gate cierra por la condición de paso, sin menú.

- **De fondo y de redacción.** Es de fondo el hallazgo cuya corrección cambia lo que un artefacto hace, obliga o afirma; el resto es de redacción. El briefing de cada pasada le pide al revisor marcar cada hallazgo como de fondo o de redacción; si el rol principal cambia una marca, lo dice en la convergencia, con su motivo.
- **Fuera del entregable.** No cuenta como de fondo sobre el entregable el hallazgo de fondo sobre el registro del REQ, su evidencia, el changelog o el mensaje del commit: va entre los residuos.
- **Defecto anterior al REQ.** El defecto que el diff del REQ no introduce ni agrava, y cuya corrección no está en el alcance aprobado, sigue [`../general/communication.md`](../general/communication.md) § "Hilo conductor y captura de tangentes". Si ahí es menor, no queda abierto en el gate ni cuenta como de fondo sobre el entregable: el rol principal lo anota en el registro del gate como anterior al REQ, con su pendiente. Si bloquea el REQ o su entrega, o es de seguridad o pérdida de datos, sigue abierto hasta que el dev responda el menú que esa regla pide: si decide corregirlo en el REQ, sigue la condición de paso; si no, queda como «descartado con OK del dev».
- **Menú.** Cuando sí queda algo abierto, el rol principal presenta al dev la convergencia por pasada —cuántos hallazgos trajo cada una, cuántos de fondo sobre el entregable, cuántos de fondo fuera de él, cuántos de redacción, y cuántos nacieron de la corrección de la pasada anterior— y le ofrece como menú ([`../general/communication.md`](../general/communication.md) § "Elecciones: menú de selección") cerrar el gate con los residuos anotados —lo que esa pasada dejó abierto— o seguir. Una fila sin resolver del `context-completeness-reviewer` no va entre los residuos: mantiene su bloqueo («Adicional transversal», abajo).
- **Cuándo va el menú.** Al converger o más tarde, solo o junto con otra pregunta al dev —el menú del corte del gate de Fase 7, o la que pida el OK para confirmar o entregar—, siempre como pregunta propia y antes de confirmar el entregable o de entregarlo fuera de la sesión (a un ambiente de revisión, a un receptor o al destino final). Mientras el dev no lo responde, el gate sigue abierto: avanza solo lo que no lo confirma ni lo saca de la sesión (la validación local, el gate de Fase 7). Si el dev elige seguir, el OK que dio junto con el menú para confirmar, entregar o cerrar no vale.
- **Antes de la convergencia.** Antes de esa pasada, solo el dev puede pedir el corte: es un override explícito suyo, también si falta la pasada sobre el diff entero. El rol principal lo anota en el registro con lo que queda abierto, y el bloqueo del `context-completeness-reviewer` se mantiene.
- **Residuos.** Los residuos con los que el dev cierra quedan en el registro como «descartado con OK del dev». El rol principal dice en el menú cuáles propone dejar como pendiente, y el dev puede cambiarlo. Un residuo que se corrige después del corte sigue la condición de paso: corrección menor o re-revisión.

**Diff entero antes de cerrar**: una re-revisión puede acotarse a las correcciones de la pasada anterior, pero el gate cierra solo si su última pasada fue sobre el diff entero del entregable; lo que esa pasada dejó abierto se cierra corregido como menor, descartado con OK del dev o anotado como defecto anterior al REQ, o abre otra pasada. Si la pasada sin hallazgos de fondo fue acotada, la siguiente va sobre el diff entero antes de ofrecer el corte. Si la rama principal avanzó, rige [`version-control.md`](version-control.md) § "Integración a la rama principal", «La principal avanzó».

**Registro del gate**: al cerrarlo, el rol principal anota en el registro del REQ, bajo «Avances realizados», cada hallazgo con el rol que lo levantó y su desenlace (corregido, menor aplicado sin re-revisión, descartado o anterior al REQ con su pendiente). Bajo «Incidencias» va solo lo que cuenta como incidencia ([`../workflow/metrics.md`](../workflow/metrics.md) § "Definiciones operativas"): el alcance que un hallazgo agrega o quita, o el defecto ajeno a lo planeado que corrige. De esas líneas sale el aporte de cada rol en Fase 9 ([`improvement.md`](improvement.md) § "Retroalimentación"); sin ellas, la etiqueta se asigna de memoria.

**Modo desatendido**: en modo desatendido ([`../general/operation-modes.md`](../general/operation-modes.md) § "Lo que ningún modo cubre"), las salidas de este gate que piden OK del dev —descartar un hallazgo, el menú del corte, el override de «Antes de la convergencia», bajar el nivel de un revisor— no se toman durante el trabajo, esté o no el dev frente a la sesión: el gate cierra por su condición de paso o es un paro, con su menú en el reporte final. En modo customizado se piden en su momento, como en `normal`.

**Mecanismo vigente**: el subagente corre en su propio contexto y se lanza con la herramienta Agent o, si el dev pidió un workflow, como agente del workflow con `agentType` del mismo subagente (supuestos R11, R12, R16 y R18 de [`platform-assumptions.md`](../methodology/platform-assumptions.md)). El revisor corre con el modelo y el esfuerzo de la sesión (supuesto R20); bajarlos pide OK del dev. El rol principal simulando al revisor en su propio contexto (persona) no cumple este gate.

Qué subagente por profile (por defecto + paralelos por dimensión): ver la matriz columna **Fase 4** en [`roles-invocation.md`](roles-invocation.md) § "Cobertura mínima por fase". Si el profile no tiene subagente formalizado, el dev declara override explícito antes de avanzar a Fase 5.

**Adicional transversal**: el `context-completeness-reviewer` se invoca en este gate cuando el artefacto producido difiere del plan aprobado en ≥1 archivo no listado o ≥1 sección no descrita, o cuando el rol principal detecta que hubo decisiones tomadas en implementación que no estaban en el plan. Aplica a cualquier profile. Output: tabla de suposiciones contexto/dominio; si hay filas no resueltas, el cierre del gate queda bloqueado hasta resolver. Ver [`plan-review.md`](plan-review.md) § "Cuándo aplica el `context-completeness-reviewer`".

## Gestión de sesiones (handoff)

### Retomar una sesión interrumpida

Al retomar un requerimiento interrumpido:

1. Leer la memoria del proyecto (`project_<nombre>.md` para contexto duradero + el `active_<proyecto>_<slug>.md` del REQ) y, si el adoptante declara memoria del equipo, los lugares que tocan al proyecto ([`../workflow/memory.md`](../workflow/memory.md) § "Memoria del equipo").
2. Leer el MD del requerimiento (`<proyecto>/changes/<fecha>-<nombre>.md`) para ver estado y, si los tiene, su `## Relevo` y su plan aprobado (`changes/plans/`).
3. Si el `active_*.md` tiene "Pendiente de entrega" → atender primero.
4. Si la última fase no está cerrada → continuar desde ahí.
5. Si se reanudó una sesión pausada, cerrar su registro en los pendientes ([`../workflow/pendings.md`](../workflow/pendings.md) § "Sesiones pausadas").

Resumir el estado en una línea al inicio:

> "Retomamos `proteger-textos-zonacliente` (en Fase 5 — falta medir el flujo principal). Claude lo mide ahora."

### Pausar y reanudar la misma sesión Claude

Cuando el dev anuncia que pausará para continuar después en otra sesión, la sesión actual debe quedar recuperable por nombre — `claude --continue` solo recupera la última, y si el dev abre una sesión intermedia se pierde el hilo. Al detectar el anuncio, y antes de cerrar el turno, Claude:

1. **Nombra la sesión.** Elige un nombre en kebab-case. En la CLI, `/rename` lo teclea el dev: Claude le da `/rename <nombre>` (supuesto R10 de [`platform-assumptions.md`](../methodology/platform-assumptions.md)) y no renombra la sesión desde su shell con `claude --resume`: probado en la CLI no interactiva, deja en el transcript de la sesión en curso una llamada interrumpida. Si la interfaz le da a Claude una herramienta que titula la sesión en curso, Claude la usa.
2. **La registra en los pendientes** con el comando de [`../workflow/pendings.md`](../workflow/pendings.md) § "Sesiones pausadas": un pendiente tipo `session`, o una nota en el que el trabajo ya tenga abierto. Si el dev dio una fecha para continuar, el pendiente la lleva (`--inicio` al crearlo; en uno existente, además de la nota, `PD curate <id> --inicio <fecha>`) y Claude la programa ([`../workflow/pendings.md`](../workflow/pendings.md) § "Continuación programada"). Si Claude tituló la sesión con su herramienta, el texto lleva el título en lugar del comando `claude --resume`. Si el nombre depende de un `/rename` que el dev no ha confirmado, el texto agrega: «si no aparece con ese nombre, `claude --resume` lista las sesiones».
3. **Confirma al dev en una línea** el nombre, cómo reanudar (en la CLI, `claude --resume <nombre>`; si Claude la tituló con su herramienta, buscándola por ese título en la lista de sesiones de esa interfaz) y la cita del pendiente ([`../general/communication.md`](../general/communication.md) § "Handoff de sesión"); con fecha programada, también cuándo continúa. Claude dice que la sesión ya tiene ese nombre solo si la tituló con su herramienta o el dev confirmó el `/rename`; si no, agrega que, sin el `/rename`, `claude --resume` sin nombre lista las sesiones.

**Comandos disponibles para el dev**:

- `claude --resume <nombre>` — reanudar por nombre.
- `claude --resume` — picker interactivo (todas las sesiones del proyecto; `Ctrl+A` para todos los proyectos).
- `claude -n <nombre>` — nombrar al iniciar una sesión nueva (si el dev quiere prefijar antes del primer turno).

### Una sesión por tema

Aplica cuando una fuente que el dev entrega o pide leer (notas de una junta, hilo de correo, lista de pendientes, reporte) trae trabajo ajeno al foco, o de varios temas sin foco previo, que le toca al dev o que se le pide a Claude y que tiene resultado propio (un correo, un cambio, una investigación). No cuentan un paso del foco, lo que Claude contesta en la misma respuesta (un dato, una aclaración) ni lo que les toca a otros. El tema que bloquea el foco, o es de seguridad o pérdida de datos, sigue [`../general/communication.md`](../general/communication.md) § "Hilo conductor y captura de tangentes".

- **Respuesta.** Claude responde lo que el dev pidió de la fuente y nombra cada uno de esos temas en una línea, con quién ya lo lleva: otra sesión, un REQ activo o un pendiente, según lo que pueda consultar. Da de alta como pendiente el que nadie lleva ([`../workflow/pendings.md`](../workflow/pendings.md) § "Dónde viven y cómo se citan").
- **Menú.** Claude lo ofrece una vez por fuente, al cierre de esa respuesta, sobre los temas que no tienen sesión. Sin foco previo, la primera opción dice qué tema propone dejar aquí.

  | Opción | Qué hace Claude |
  |---|---|
  | Una sesión por tema (Recomendado) | Abre una por cada tema, o por los que el dev nombre, y sigue aquí con el foco |
  | Dejarlos anotados | Sigue con el foco; los temas quedan como pendientes |
  | Tratarlos aquí | Los trabaja en esta sesión |

- **Apertura.** Claude abre cada sesión como en [`plan-division.md`](plan-division.md) § "Ejecución", «Apertura» (supuestos R44 y R51), con el sí del dev al menú, y lo anota en el pendiente del tema, si lo tiene; si la interfaz no deja abrir ni proponer alguna, Claude le da al dev su encargo listo. El encargo basta sin la conversación: el tema y qué se pide; la fuente (ruta, identificador o enlace) con el fragmento que le toca; lo ya averiguado, con su fuente; el paso que le toca al dev, si lo hay, con su motivo (la decisión o la regla que lo reserva, citada, o por qué Claude no puede hacerlo); y los temas que esa sesión no toca.
- **Después.** Claude no trabaja aquí un tema que ya tiene su sesión: lo nuevo que surja sobre él se lo dice al dev y, si llega el aviso de esa sesión, lo reporta en una línea y sigue con el foco.
- **Modo de operación.** En modo desatendido, y en toda sesión hija sea cual sea su modo, rige [`../general/operation-modes.md`](../general/operation-modes.md) § "Sesiones hijas", «Temas de una fuente».

### Relevo por git

Para continuar un REQ en otra máquina, o para que otro dev lo continúe, el relevo va por git: `--resume` no cruza de máquina y la bitácora de relevo es local ([`../workflow/logbook.md`](../workflow/logbook.md); mecánica en [`../tooling/logbook.md`](../tooling/logbook.md)). Lo que viaja es el Change MD con su `## Relevo`, el plan aprobado y la rama del trabajo. El protocolo:

- **Relevar.** Al pausar para un relevo, Claude escribe en `## Relevo` del Change MD los próximos pasos, con el motivo del que le toque a un dev, y el **«Trabajo en vuelo»**: cómo **relanzar** los agentes o scripts que quedaron a medias. Es prosa que Claude escribe, porque los procesos no se serializan y el hook no los introspecta. Después confirma y entrega de inmediato el registro y su plan aprobado ([`../workflow/changes.md`](../workflow/changes.md) § "Relevo").
- **Retomar.** En la otra máquina, quien retoma trae el repo y corre `/logbook retomar <ruta-del-Change-MD>`, que lee el Change MD, su `## Relevo` y su plan aprobado; hace checkout de la rama del trabajo y abre una **sesión nueva** alimentada con ellos. **Continúa el mismo Change MD** (no crea uno nuevo): el registro ya está entregado. Relanza el trabajo en vuelo desde `## Relevo`.
- **Reconciliación al volver a un REQ ya relevado.** Si alguien vuelve a un REQ que otro ya continuó o cerró, el registro entregado en git es el **canónico**: Claude avisa y, con el OK del dev, reconcilia el trabajo local sin confirmar sobre la rama, **sin duplicarlo**.
- **Modo exploratorio** (sin REQ formal): se reanuda con **`--resume` local** del mismo dev y no se releva hasta formalizarse en REQ (ver [`../workflow/logbook.md`](../workflow/logbook.md) § "Dos modos").

## Incidencias durante el trabajo

(Para incidentes detectados post-entrega final, ver [incidents.md](../general/incidents.md).)

Cambios menores que surgen durante el trabajo (renombre de columna, archivo SQL faltante, bug detectado en repaso) se tratan como **incidencias durante el trabajo** — no como sub-requerimientos — siempre que no afecten el plan original.

Claude propone el cambio en una línea y procede con aprobación implícita o explícita. **No vuelve a clarificación ni genera estimado nuevo.** En un modo de operación que cubre la clave `replanning`, procede y lo reporta; la incidencia que agrega una ruta que el plan no listaba, o el cambio que exige volver a Fase 3, entra como plan delta ([`../general/operation-modes.md`](../general/operation-modes.md) § "Claves").

**No califica como incidencia** un cambio de **configuración global / alto radio de impacto**: uno cuyos dependientes no son los callers de un símbolo sino una **clase dispersa de consumidores** (p. ej. una directiva que altera cómo se resuelve un comportamiento transversal —rutas/referencias, codificación, enrutamiento—). Aunque el diff sea de una línea y lo dispare un incidente, **exige volver a Fase 3** (plan-review + enumeración de dependientes); tramitarlo como incidencia salta esos gates. Cada profile concreta qué patrones cuentan como config global (ver los disparadores de alcance en `profiles/<profile>/roles.md`).

Al resolver, documentar de inmediato en la memoria del proyecto (lo duradero en `project_<nombre>.md`; lo propio del REQ en su `active_<proyecto>_<slug>.md`). Si el adoptante declara memoria del equipo, lo duradero que le sirve a otro dev va allá ([`../workflow/memory.md`](../workflow/memory.md) § "Memoria del equipo"):
- Qué fue (una línea).
- Cómo se resolvió (una línea).
- Si requiere paso adicional en la entrega final → "Pendiente de entrega" del `active_*.md`.
