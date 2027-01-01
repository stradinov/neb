# Validación y entrega

Validación, entrega, cierre. (Entrega específica por profile: ver `profiles/<profile>/deployment.md`.)

## Validación

Los 4 tipos de validación (con ambiente de revisión, con ciclo de revisión cliente, sin ambiente pero con artefactos, sin artefactos) viven en [`../methodology/vocabulary.md`](../methodology/vocabulary.md) § "Tipos de validación". El profile determina cuál aplica; los profiles de proceso (`self-applied` y overlays) validan con el mecanismo verificable de su entregable (ver la nota en esa sección).

Salvo lo que valida un tercero, Claude corre los flujos del plan de pruebas y al dev le pide solo el paso que le toca, con el motivo ([`../general/communication.md`](../general/communication.md) § "Avance del trabajo: ejecuta-y-reporta vs. gate", «Con el OK, ejecuta Claude»). El dev puede probar por su cuenta el que quiera.

Si algo falla: quien lo probó describe el error → Claude diagnostica → fix → revalidar. La otra salida, que el dev acepte la fila sin cumplir, va en la pregunta del paso 4 de § "Cierre del requerimiento". Una corrección en la misma sesión **no vuelve a clarificación** salvo que el alcance cambie.

## Transiciones especiales de estado

Aplican sobre el ENUM de estados (ver [`../methodology/vocabulary.md`](../methodology/vocabulary.md) § "Estados del requerimiento"):

- **Validación implícita** (sin artefactos: docs, metodología): `En progreso` → `Cerrado` directo. Se omiten `En validación` y `Listo para aprobación`.
- **Cambios sin ambiente de revisión pero con artefactos** (scripts, migraciones, CLI): `En progreso` → `En validación` → `Cerrado`. Se omite `Listo para aprobación`.
- **Validación falla**: `En validación` → `En progreso` sin formalizar, salvo que el dev acepte la fila (§ "Cierre del requerimiento", paso 4, «Fila que no cumple»).
- **Falla tras la entrega final**: la evidencia de la entrega muestra una falla → `En progreso`; rige [`../general/incidents.md`](../general/incidents.md) y el OK de cierre caduca (§ "Cierre del requerimiento", paso 4).
- **Aporte al núcleo, incorporación de un PR y adecuación a la plataforma**: no abren registro ni recorren estados. El aporte es parte de la Fase 9 del REQ que lo originó ([`upstream-contribution.md`](upstream-contribution.md)); la incorporación tiene sus gates en [`../profiles/self-applied/deployment.md`](../profiles/self-applied/deployment.md) § "Incorporar un PR"; la adecuación, los suyos en [`../profiles/self-applied/platform-adaptation.md`](../profiles/self-applied/platform-adaptation.md) § "Piso".

## Confirmación del cambio y entrega

La política universal de control de cambios (autorización en Fase 4, ownership de `.md`, punto de restauración, mecanismo de versionamiento por profile) vive en [change-control.md](change-control-gate.md). Su concretización git (formato de commits, push, ramas, CHANGELOG) en [`process/version-control.md`](version-control.md). Cada profile documenta su mecanismo en `profiles/<profile>/deployment.md`.

## Pre-condiciones de entrega final

Independiente del profile:

- **Punto de restauración**: debe existir un estado previo recuperable antes de la entrega final (ver [change-control-policy.md](../methodology/change-control-policy.md) § "Punto de restauración"). Sin él no hay rollback rápido — ver [incidents.md](../general/incidents.md).
- Condiciones adicionales por profile (BD, routing crítico, firma del cliente, etc.): ver `profiles/<profile>/deployment.md`.

Pasos específicos por profile: `profiles/<profile>/deployment.md`.

## Definición de done

Los criterios de completitud (obligatorios que bloquean el cierre, checkpoint, confirmación post-entrega) viven en [`../methodology/done-criteria.md`](../methodology/done-criteria.md). El cierre (abajo) los verifica.

## Pre-ejecución de Fase 7 (gate de subagente)

Antes de ejecutar la entrega final (deploy a prod, `git push` cuando es la entrega final del profile, `pscp`/`ssh`, notificación al cliente), el rol principal (persona) invoca al menos un subagente del profile como último gate adversarial. El briefing describe el **artefacto final + ambiente destino** usando la misma plantilla que Fase 3 (ver [`process/plan-review.md`](plan-review.md) § "Plantilla de briefing").

**Condición de paso**: cero hallazgos abiertos sobre el artefacto final y su ambiente destino — cada hallazgo corregido y re-revisado por un subagente del profile, corregido como menor, descartado con OK del dev o anotado como defecto anterior al REQ con su pendiente — y la última pasada del gate sobre el artefacto final entero y su ambiente destino («Corte por convergencia y diff entero»).

**Corrección menor**: no pide por sí sola otra pasada de este gate ni OK del dev la corrección que cumple las tres condiciones de [`execution.md`](execution.md) § "Cierre de Fase 4 (gate de subagente)", «Corrección menor», ni la de lo que acompaña a la entrega sin ser parte del entregable:

- el borrador de un menú o de una pregunta al dev;
- el procedimiento de entrega (los pasos y comandos con que Claude entregará), si la corrección no cambia un comando, el orden de los pasos ni una autorización que toque el destino. Si cambia alguno, el hallazgo cuenta como de fondo sobre el artefacto final y su ambiente destino. Seguir por otra vía porque la primera falló o se la negaron a Claude cuenta como cambiar un comando, salvo que el procedimiento revisado ya la traiga. El mensaje de un commit no cuenta como parte del comando: su corrección sigue las tres condiciones.

El rol principal la anota en el registro como aplicada sin re-revisión y la nombra en el reporte de la entrega. Si llega después del OK del dev y cambia un dato que la pregunta dice, como el asunto de un commit, pide otro OK; corregir el contenido de un archivo que la pregunta solo nombra, no. Una fila sin resolver del `context-completeness-reviewer` conserva su bloqueo también sobre el menú y el procedimiento («Adicional transversal», abajo).

**Corte por convergencia y diff entero**: rigen como en [`execution.md`](execution.md) § "Cierre de Fase 4 (gate de subagente)", «Corte por convergencia» y «Diff entero antes de cerrar», sobre el artefacto final y su ambiente destino. Si la rama principal avanzó, rige [`version-control.md`](version-control.md) § "Integración a la rama principal", «La principal avanzó».

**Registro del gate**: como en [`execution.md`](execution.md) § "Cierre de Fase 4 (gate de subagente)": al cerrarlo, el rol principal anota en el registro del REQ cada hallazgo con el rol que lo levantó y su desenlace.

**Mecanismo vigente**: el mismo de [`execution.md`](execution.md) § "Cierre de Fase 4 (gate de subagente)" — el subagente corre en su propio contexto y se lanza con la herramienta Agent o, si el dev pidió un workflow, como agente del workflow con `agentType` (supuestos R11, R16 y R18 de [`platform-assumptions.md`](../methodology/platform-assumptions.md)). El revisor corre con el modelo y el esfuerzo de la sesión (supuesto R20); bajarlos pide OK del dev. El rol principal simulando al revisor (persona) no cumple este gate.

Qué subagente por profile (default + obligatorio adicional por dimensión, p. ej. `security-reviewer` si el deploy toca auth/datos sensibles, `database-engineer` si hay DDL): ver la matriz columna **Fase 7** en [`roles-invocation.md`](roles-invocation.md) § "Cobertura mínima por fase". Si el profile no tiene subagente formalizado, el dev declara override explícito.

**Adicional transversal**: el `context-completeness-reviewer` se invoca en este gate siempre que la entrega final cruce un ambiente compartido (PRD, repo público, doc al cliente). Aplica a cualquier profile. Output: tabla de suposiciones contexto/dominio; si hay filas no resueltas, el gate de entrega queda bloqueado hasta resolver. Ver [`plan-review.md`](plan-review.md) § "Cuándo aplica el `context-completeness-reviewer`".

## Cierre del requerimiento

El momento del cierre depende de la entrega final del profile (`profiles/<profile>/deployment.md`); `Cerrado` registra la entrega final verificada ([`../methodology/vocabulary.md`](../methodology/vocabulary.md) § "Estados del requerimiento"):

- **Push único** — la entrega final es el push del repo que guarda el registro: el cierre va antes y `Cerrado` viaja en ese push (paso 6).
- **Entrega aparte** — deploy, envío al cliente, aprobación del receptor o push de otro repo: el cierre va después, con la evidencia de la entrega; el paso 6 no aplica.
- **Sin entrega** (p. ej. research local): el REQ cierra por el criterio de su profile.

El gate de § "Pre-ejecución de Fase 7 (gate de subagente)" queda cerrado antes de la pregunta del paso 4, o su menú del corte va junto con ella cuando esa pregunta llega antes de la entrega ([`execution.md`](execution.md) § "Cierre de Fase 4 (gate de subagente)", «Corte por convergencia»).

**Modo de operación.** En un modo de operación que cubre la clave `closure`, Claude no hace la pregunta del paso 4: el REQ pasa a `Cerrado` cuando la evidencia del plan de pruebas está medida. Con un flujo que solo el dev puede validar conserva su estado, con su pendiente; una fila que no cumple se corrige y se revalida (§ "Validación") y, si no admite corrección o corregirla excede el alcance aprobado, en modo desatendido es un paro y en modo customizado Claude se lo pregunta al dev en su momento ([`../general/operation-modes.md`](../general/operation-modes.md) § "Claves" y § "Lo que ningún modo cubre"). Al marcar `Cerrado`, Claude archiva sin pregunta los pendientes del `### Entra` que el REQ resolvió («Pendientes que el REQ resolvió», abajo) y los nombra en su reporte.

1. Verificar pendientes — sección "Pendiente de entrega" del `active_*.md` del REQ + tareas abiertas. Claude reúne los pendientes de `neb.db` que el REQ resolvió, de los que su registro cita en `### Entra`, y los nombra en la pregunta del paso 4.
2. Si queda algo por entregar o una tarea abierta → notificar y preguntar si resolverlo antes de cerrar.
3. Presentar el **Reporte de cierre** — llenar el bloque de "Uso de API" con `/neb-usage --write <change MD>` ([`../workflow/metrics.md`](../workflow/metrics.md) § "Tokens, costo y breakdown por modelo"), leer la sección `## Reporte de cierre` del draft del Change MD y mostrarla al dev inline. Si el bloque no se pudo llenar, indicarlo. Si el cierre llega después (evidencia diferida, paso 4), Claude vuelve a correr `/neb-usage --write` al cerrar.
4. Si no queda nada por entregar ni tarea abierta (o el dev decide no continuar) → preguntar:
   > "¿El requerimiento se da por terminado? Evidencia: <flujo del plan de pruebas → dato medido>. Al confirmarlo, Claude pasa a Documentación (Fase 8)."
   - La línea «Evidencia» lleva lo que Claude midió de los flujos del plan de pruebas; en profiles de proceso, el resultado del mecanismo verificable de su profile; en ciclo de revisión con el cliente, la aprobación del receptor; en validación implícita, el cambio que el dev revisa en contexto ([`../methodology/vocabulary.md`](../methodology/vocabulary.md) § "Tipos de validación").
   - Si falta medir un flujo, Claude no pregunta por el cierre: dice cuál falta y lo mide, le pide al dev el paso que le toca o dice a qué tercero espera (§ "Validación").
   - **Fila que no cumple.** Lo normal es corregir y revalidar (§ "Validación"). Si la fila no admite corrección, corregirla excede el alcance aprobado o el dev pide seguir así, la pregunta lleva lo que pide [`../methodology/done-criteria.md`](../methodology/done-criteria.md) § "Obligatorios (bloquean el cierre)", «Fila aceptada sin cumplir», y ofrece como opciones corregir y revalidar o aceptarla.
     - Si la fila corre antes de la entrega final, va en la pregunta que la autoriza, también en complejidad alta; si esa entrega es autónoma, Claude pregunta antes de entregar. Si no, va en la de cierre.
     - Un OK a una pregunta que no nombró la fila no la acepta, y la aprobación del receptor no lo sustituye.
     - Aceptada, la fila no se vuelve a preguntar ni impide el cierre diferido, salvo que una corrección posterior toque lo que la fila mide: entonces se mide de nuevo, y la aceptación anterior no cubre el resultado nuevo.
     - Rige también en la pregunta de entrega y cierre propia del profile.
   - El OK a la pregunta con evidencia cumple «Validación superada» ([`../methodology/done-criteria.md`](../methodology/done-criteria.md) § "Obligatorios"): Claude no antepone otra solicitud de validación. El dev puede responder que no y probar por su cuenta antes de cerrar.
   - **Un solo OK para entregar y cerrar.** La pregunta va junto con la autorización de la entrega final: «¿Se entrega y se cierra? Evidencia de validación: <…>; al entregar, Claude verifica <SHA en el remoto, flujo en el destino de la entrega, aprobación del receptor>». Con push único, ese OK autoriza también el push del entregable, incluido su componente de código. La pregunta cumple además [`version-control.md`](version-control.md) § "Push", «Después de validar». Sin entrega, o si la entrega ya ocurrió, va la pregunta de arriba.
     - Con push único, Claude marca `Cerrado` y entrega en el mismo push (paso 6). Con entrega aparte, entrega y verifica primero lo que no guarda el registro y, al final, marca `Cerrado` con esa evidencia y entrega el registro (paso 5).
     - Si a la entrega le falta evidencia (el flujo todavía no ocurre en el destino de la entrega), el REQ conserva su estado y Claude anota en el registro, en «Entregas › Final (Aprobación)», la parte de cierre del OK: la fecha y la evidencia que espera; entrega esa anotación de inmediato para que otra sesión la lea. Cuando esa evidencia cumple el plan de pruebas, Claude cierra sin volver a preguntar y lo reporta, también en otra sesión. La autorización de la entrega en sí no se reutiliza, y donde el push del registro es por sí mismo una entrega ([`version-control.md`](version-control.md) § "Push", entrega temprana del registro), ese push diferido pide su OK.
     - Si la evidencia muestra una falla, rige [`../general/incidents.md`](../general/incidents.md): el REQ vuelve a `En progreso` (§ "Transiciones especiales de estado") y el OK caduca. Una corrección que no es menor (§ "Pre-ejecución de Fase 7 (gate de subagente)", «Corrección menor») entre el OK y la entrega también lo anula. Cerrar aceptando una falla de la entrega pide una pregunta de cierre nueva («Fila que no cumple»): el OK que caducó no la cubre.
     - Si el dev decide cerrar sin evidencia de la entrega, Claude cierra con su OK y da de alta el seguimiento diferido ([`../methodology/done-criteria.md`](../methodology/done-criteria.md) § "Confirmación post-entrega", punto 2).
     - En complejidad alta, el OK previo cubre la entrega, no el cierre: con la evidencia de la entrega, Claude hace la pregunta de cierre (punto 3 de esa sección); con push único, el cierre va en un commit posterior.
   - **Pendientes que el REQ resolvió.** La pregunta de cierre nombra, con su cita canónica, los pendientes del `### Entra` que el REQ resolvió. El OK al cierre los cubre, salvo los que el dev excluya.
     - Al marcar `Cerrado`, no antes (con push único, cuando `git ls-remote` ya muestra el SHA entregado), Claude corre `PD archive <id> resolved-by-req "<REQ>"` ([`../tooling/pendings.md`](../tooling/pendings.md); `<id>` es el número, sin `PD-`) por cada uno, sin preguntarlo aparte, y lo da por hecho solo si la salida dice `archive OK`; si no lo dice, lo reporta con su cita y el REQ sigue `Cerrado`.
     - Si el cierre queda diferido, Claude anota la lista en el registro junto a la parte de cierre del OK.
     - Si el profile trae su propia pregunta de entrega y cierre, Claude le agrega esta lista; un pendiente que la pregunta no nombró no queda cubierto por el OK.
5. Al confirmar → marcar `Cerrado` en el MD (ver [`workflow/index.md`](../workflow/index.md) § "Estados del requerimiento"). Marcar `Cerrado` y **confirmar+entregar el Change MD son un solo acto**:
   - El commit final y el push del Change MD se ejecutan en el mismo acto de marcar `Cerrado`, sin esperar una indicación separada del dev: son `.md`-only, autónomos por ownership `.md` (ver [change-control.md](change-control-gate.md) y [`process/version-control.md`](version-control.md) § "Push"), salvo donde el push del registro es por sí mismo una entrega del profile: ahí sigue el gate de esa entrega. Cubre el push del **Change MD**, no del entregable.
   - `Cerrado` se marca solo cuando el REQ alcanza el cierre por el criterio de su profile (en `self-applied`, tras la revisión de roles + coherencia; ver `profiles/<profile>/deployment.md`) y, con entrega aparte, con la evidencia de la entrega.
   - Con push único, `Cerrado` vale cuando `git ls-remote` muestra el SHA entregado. Si el push falla, Claude reintenta bajo el mismo OK solo tras una corrección menor que no pida otro OK (§ "Pre-ejecución de Fase 7 (gate de subagente)", «Corrección menor»), la regeneración de `CHANGELOG.md` ([`version-control.md`](version-control.md) § "Gate pre-push") o la actualización de la rama con la principal mientras ese OK siga valiendo ([`version-control.md`](version-control.md) § "Integración a la rama principal", «La principal avanzó», paso 7; si el remoto rechazó el push, antes rige «Rechazo»), y entonces `**Commits:**` lista los hashes previos y «esta confirmación»; una corrección que no es menor, o una menor que pide otro OK, anula el OK y el registro vuelve a su estado anterior.
   - **Entrega temprana**: si el registro se entregó antes, por un relevo o porque el dev pidió push ([`../workflow/changes.md`](../workflow/changes.md) § "Ciclo de vida del draft"), al cierre solo se confirma/entrega el delta restante del Change MD.
6. **Entrega final con push único** — entrega el entregable + documentación juntos según `profiles/<profile>/deployment.md`, con `Cerrado` en el mismo push (la integración previa a la rama principal sigue [`version-control.md`](version-control.md) § "Integración a la rama principal"). El entregable sigue su gate de validación/entrega por profile. Con entrega aparte, este paso no aplica: la entrega ya ocurrió.
7. Proceder a Fase 8.
